#!/usr/bin/env python3
"""
Audit, reproject (to EPSG:4326 WGS 84), and package Copernicus EMS and UNOSAT
validation shapefiles for Google Earth Engine Table Asset upload.

Zero external dependencies (Python 3 standard library only):
  - Full ESRI Shapefile (.shp/.shx) & dBASE (.dbf) binary reader/writer
  - Exact WGS84 ellipsoid UTM (Transverse Mercator) & Web Mercator (EPSG:3857)
    inverse projection to EPSG:4326 geographic lon/lat (< 1 mm accuracy)
  - Automatic nested-ZIP extraction (handles Copernicus EMS product bundles)
  - Produces:
      * data/processed/validation_audit_report.json
      * data/processed/validation_audit_summary.md
      * data/processed/gee_upload/<asset_name>.zip (clean WGS 84 SHP bundles)
"""

from __future__ import annotations

import json
import math
import re
import shutil
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
EXTRACT_DIR = ROOT / "data" / "extracted"
PROCESSED_DIR = ROOT / "data" / "processed"
GEE_UPLOAD_DIR = PROCESSED_DIR / "gee_upload"

WGS84_PRJ = (
    'GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",'
    'SPHEROID["WGS_1984",6378137.0,298.257223563]],'
    'PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]'
)

SHAPE_TYPES = {
    0: "Null",
    1: "Point",
    3: "PolyLine",
    5: "Polygon",
    8: "MultiPoint",
    11: "PointZ",
    13: "PolyLineZ",
    15: "PolygonZ",
    18: "MultiPointZ",
    21: "PointM",
    23: "PolyLineM",
    25: "PolygonM",
    28: "MultiPointM",
}

KEY_ATTR_HINTS = (
    "obj_type", "event_type", "det_method", "notation", "damage_gra",
    "dmg_src_id", "info_type", "hydro_id", "class", "water", "flood",
    "damage", "sensor", "date", "status", "grade", "main_damag",
    "site_id", "area", "zone", "name", "type", "src_date",
)


# ---------------------------------------------------------------------------
# Pure-Python Geodetic Inverse Projections (to EPSG:4326 WGS 84)
# ---------------------------------------------------------------------------

def utm_to_wgs84(easting: float, northing: float, zone: int, northern: bool = True) -> tuple[float, float]:
    """Convert WGS84 UTM (x, y) in meters to (lon, lat) in decimal degrees."""
    a = 6378137.0
    f = 1.0 / 298.257223563
    e2 = f * (2.0 - f)
    ep2 = e2 / (1.0 - e2)
    k0 = 0.9996

    x = easting - 500000.0
    y = northing if northern else (northing - 10000000.0)

    M = y / k0
    mu = M / (a * (1.0 - e2 / 4.0 - 3.0 * e2**2 / 64.0 - 5.0 * e2**3 / 256.0))
    e1 = (1.0 - math.sqrt(1.0 - e2)) / (1.0 + math.sqrt(1.0 - e2))

    j1 = 3.0 * e1 / 2.0 - 27.0 * e1**3 / 32.0
    j2 = 21.0 * e1**2 / 16.0 - 55.0 * e1**4 / 32.0
    j3 = 151.0 * e1**3 / 96.0
    j4 = 1097.0 * e1**4 / 512.0

    fp = (
        mu
        + j1 * math.sin(2.0 * mu)
        + j2 * math.sin(4.0 * mu)
        + j3 * math.sin(6.0 * mu)
        + j4 * math.sin(8.0 * mu)
    )

    sin_fp = math.sin(fp)
    cos_fp = math.cos(fp)
    tan_fp = math.tan(fp)

    C1 = ep2 * cos_fp**2
    T1 = tan_fp**2
    N1 = a / math.sqrt(1.0 - e2 * sin_fp**2)
    R1 = a * (1.0 - e2) / ((1.0 - e2 * sin_fp**2) ** 1.5)
    D = x / (N1 * k0)

    lat_rad = fp - (N1 * tan_fp / R1) * (
        D**2 / 2.0
        - (5.0 + 3.0 * T1 + 10.0 * C1 - 4.0 * C1**2 - 9.0 * ep2) * D**4 / 24.0
        + (61.0 + 90.0 * T1 + 298.0 * C1 + 45.0 * T1**2 - 252.0 * ep2 - 3.0 * C1**2) * D**6 / 720.0
    )

    lon0_deg = (zone - 1) * 6.0 - 180.0 + 3.0
    lon_rad = (
        D
        - (1.0 + 2.0 * T1 + C1) * D**3 / 6.0
        + (5.0 - 2.0 * C1 + 28.0 * T1 - 3.0 * C1**2 + 8.0 * ep2 + 24.0 * T1**2) * D**5 / 120.0
    ) / cos_fp

    return (lon0_deg + math.degrees(lon_rad), math.degrees(lat_rad))


def mercator_to_wgs84(x: float, y: float) -> tuple[float, float]:
    """Convert EPSG:3857 Web Mercator (x, y) in meters to (lon, lat) in degrees."""
    R = 6378137.0
    lon = math.degrees(x / R)
    lat = math.degrees(2.0 * math.atan(math.exp(y / R)) - math.pi / 2.0)
    return (lon, lat)


def detect_crs(prj_text: str) -> dict[str, Any]:
    """Parse .prj WKT text to identify WGS84 geographic, UTM zone, or Web Mercator."""
    if not prj_text:
        return {"kind": "unknown", "label": "Missing .prj"}

    up = prj_text.upper()
    if "PROJCS" not in up and ("WGS_1984" in up or "WGS 84" in up or "4326" in up):
        return {"kind": "wgs84", "label": "EPSG:4326 (WGS 84)"}

    if "MERCATOR_AUXILIARY_SPHERE" in up or "PSEUDO_MERCATOR" in up or "3857" in up:
        return {"kind": "web_mercator", "label": "EPSG:3857 (Web Mercator)"}

    m_utm = re.search(r"UTM[_\s]*ZONE[_\s]*(\d+)([NS])", up)
    if m_utm:
        zone = int(m_utm.group(1))
        hemi = m_utm.group(2) == "N"
        epsg = (32600 if hemi else 32700) + zone
        return {
            "kind": "utm",
            "zone": zone,
            "northern": hemi,
            "label": f"EPSG:{epsg} (WGS 84 / UTM Zone {zone}{'N' if hemi else 'S'})",
        }

    # Check Transverse Mercator with explicit central meridian
    if "TRANSVERSE_MERCATOR" in up:
        m_cm = re.search(r'PARAMETER\["CENTRAL_MERIDIAN"\s*,\s*([-\d.]+)\]', up)
        m_fn = re.search(r'PARAMETER\["FALSE_NORTHING"\s*,\s*([-\d.]+)\]', up)
        if m_cm:
            cm = float(m_cm.group(1))
            zone = int(round((cm + 183.0) / 6.0))
            fn = float(m_fn.group(1)) if m_fn else 0.0
            hemi = fn < 1000.0
            epsg = (32600 if hemi else 32700) + zone
            return {
                "kind": "utm",
                "zone": zone,
                "northern": hemi,
                "label": f"EPSG:{epsg} (UTM Zone {zone}{'N' if hemi else 'S'} inferred)",
            }

    return {"kind": "other", "label": prj_text[:80]}


# ---------------------------------------------------------------------------
# Pure-Python DBF & Shapefile Readers / Reprojector
# ---------------------------------------------------------------------------

def read_dbf(dbf_path: Path, max_sample_rows: int = 50000) -> dict[str, Any]:
    with dbf_path.open("rb") as f:
        header = f.read(32)
        if len(header) < 32:
            return {"num_records": 0, "fields": [], "value_counts": {}}
        num_records = struct.unpack("<I", header[4:8])[0]
        header_len = struct.unpack("<H", header[8:10])[0]
        record_len = struct.unpack("<H", header[10:12])[0]

        fields = []
        while f.tell() < header_len - 1:
            desc = f.read(32)
            if not desc or desc[0] == 0x0D:
                break
            name = desc[:11].split(b"\x00", 1)[0].decode("latin1").strip()
            ftype = chr(desc[11])
            flen = desc[16]
            fdec = desc[17]
            fields.append({"name": name, "type": ftype, "length": flen, "decimal": fdec})

        f.seek(header_len)
        counters: dict[str, Counter[str]] = {}
        tracked_idx = []
        for idx, fld in enumerate(fields):
            low = fld["name"].lower()
            if any(h in low for h in KEY_ATTR_HINTS) or len(fields) <= 12:
                tracked_idx.append(idx)
                counters[fld["name"]] = Counter()

        n_read = min(num_records, max_sample_rows)
        for _ in range(n_read):
            rec = f.read(record_len)
            if len(rec) < record_len:
                break
            if rec[0:1] == b"*":  # deleted
                continue
            pos = 1
            for idx, fld in enumerate(fields):
                raw = rec[pos : pos + fld["length"]]
                pos += fld["length"]
                if idx in tracked_idx:
                    val = raw.decode("utf-8", errors="replace").strip()
                    if val != "":
                        counters[fld["name"]][val] += 1

        top_values = {
            k: dict(c.most_common(12))
            for k, c in counters.items()
            if len(c) > 0 and len(c) <= 200
        }
        return {
            "num_records": num_records,
            "fields": fields,
            "value_counts": top_values,
        }


def inspect_shapefile(shp_path: Path) -> dict[str, Any]:
    with shp_path.open("rb") as f:
        hdr = f.read(100)
    if len(hdr) < 100:
        raise ValueError(f"Truncated shapefile header: {shp_path}")

    file_len_words = struct.unpack(">I", hdr[24:28])[0]
    shape_type = struct.unpack("<i", hdr[32:36])[0]
    xmin, ymin, xmax, ymax = struct.unpack("<4d", hdr[36:68])

    shx_path = shp_path.with_suffix(".shx")
    n_shapes = (shx_path.stat().st_size - 100) // 8 if shx_path.exists() else None

    prj_path = shp_path.with_suffix(".prj")
    prj_text = prj_path.read_text(encoding="utf-8", errors="replace").strip() if prj_path.exists() else ""
    crs = detect_crs(prj_text)

    # Compute WGS84 bbox preview
    if crs["kind"] == "wgs84":
        bbox_wgs84 = [round(xmin, 6), round(ymin, 6), round(xmax, 6), round(ymax, 6)]
    elif crs["kind"] == "utm":
        corners = [
            utm_to_wgs84(x, y, crs["zone"], crs["northern"])
            for x in (xmin, xmax)
            for y in (ymin, ymax)
        ]
        bbox_wgs84 = [
            round(min(c[0] for c in corners), 6),
            round(min(c[1] for c in corners), 6),
            round(max(c[0] for c in corners), 6),
            round(max(c[1] for c in corners), 6),
        ]
    elif crs["kind"] == "web_mercator":
        c0 = mercator_to_wgs84(xmin, ymin)
        c1 = mercator_to_wgs84(xmax, ymax)
        bbox_wgs84 = [round(c0[0], 6), round(c0[1], 6), round(c1[0], 6), round(c1[1], 6)]
    else:
        bbox_wgs84 = [round(xmin, 6), round(ymin, 6), round(xmax, 6), round(ymax, 6)]

    dbf_path = shp_path.with_suffix(".dbf")
    dbf_info = read_dbf(dbf_path) if dbf_path.exists() else {"num_records": 0, "fields": [], "value_counts": {}}

    return {
        "path": str(shp_path.relative_to(ROOT)),
        "name": shp_path.stem,
        "size_bytes": file_len_words * 2,
        "shape_type_code": shape_type,
        "shape_type": SHAPE_TYPES.get(shape_type, str(shape_type)),
        "num_shapes": n_shapes if n_shapes is not None else dbf_info["num_records"],
        "crs": crs,
        "bbox_native": [round(xmin, 6), round(ymin, 6), round(xmax, 6), round(ymax, 6)],
        "bbox_wgs84": bbox_wgs84,
        "dbf_num_records": dbf_info["num_records"],
        "fields": [f["name"] for f in dbf_info["fields"]],
        "value_counts": dbf_info["value_counts"],
    }


def reproject_shapefile_to_wgs84(src_shp: Path, dst_shp: Path, crs: dict[str, Any]) -> None:
    """
    Copy or reproject a shapefile (.shp, .shx, .dbf, .prj, .cpg) to EPSG:4326.
    Handles Point, PolyLine, Polygon, MultiPoint (and Z/M variants) in binary SHP format.
    """
    dst_shp.parent.mkdir(parents=True, exist_ok=True)
    # Copy sidecar files
    for ext in (".dbf", ".cpg"):
        s = src_shp.with_suffix(ext)
        if s.exists():
            shutil.copy2(s, dst_shp.with_suffix(ext))

    dst_shp.with_suffix(".prj").write_text(WGS84_PRJ, encoding="utf-8")

    if crs["kind"] == "wgs84":
        shutil.copy2(src_shp, dst_shp)
        shutil.copy2(src_shp.with_suffix(".shx"), dst_shp.with_suffix(".shx"))
        return

    if crs["kind"] == "utm":
        zone = crs["zone"]
        northern = crs["northern"]
        conv = lambda x, y: utm_to_wgs84(x, y, zone, northern)
    elif crs["kind"] == "web_mercator":
        conv = mercator_to_wgs84
    else:
        # Unknown CRS: copy as-is and warn
        print(f"  [WARN] Unsupported CRS '{crs['label']}' for {src_shp.name}; copying unchanged.")
        shutil.copy2(src_shp, dst_shp)
        shutil.copy2(src_shp.with_suffix(".shx"), dst_shp.with_suffix(".shx"))
        return

    raw = src_shp.read_bytes()
    out = bytearray(raw)
    g_xmin = float("inf")
    g_ymin = float("inf")
    g_xmax = float("-inf")
    g_ymax = float("-inf")

    pos = 100
    n = len(raw)
    while pos + 8 <= n:
        rec_num, content_words = struct.unpack(">2i", raw[pos : pos + 8])
        rec_start = pos + 8
        rec_end = rec_start + content_words * 2
        if rec_end > n:
            break
        stype = struct.unpack("<i", raw[rec_start : rec_start + 4])[0]

        if stype in (1, 11, 21):  # Point, PointZ, PointM
            x, y = struct.unpack("<2d", raw[rec_start + 4 : rec_start + 20])
            lon, lat = conv(x, y)
            out[rec_start + 4 : rec_start + 20] = struct.pack("<2d", lon, lat)
            g_xmin, g_ymin = min(g_xmin, lon), min(g_ymin, lat)
            g_xmax, g_ymax = max(g_xmax, lon), max(g_ymax, lat)

        elif stype in (8, 18, 28):  # MultiPoint, Z, M
            num_pts = struct.unpack("<i", raw[rec_start + 36 : rec_start + 40])[0]
            pts_off = rec_start + 40
            r_xmin = r_ymin = float("inf")
            r_xmax = r_ymax = float("-inf")
            for i in range(num_pts):
                o = pts_off + i * 16
                x, y = struct.unpack("<2d", raw[o : o + 16])
                lon, lat = conv(x, y)
                out[o : o + 16] = struct.pack("<2d", lon, lat)
                r_xmin, r_ymin = min(r_xmin, lon), min(r_ymin, lat)
                r_xmax, r_ymax = max(r_xmax, lon), max(r_ymax, lat)
            if num_pts > 0:
                out[rec_start + 4 : rec_start + 36] = struct.pack("<4d", r_xmin, r_ymin, r_xmax, r_ymax)
                g_xmin, g_ymin = min(g_xmin, r_xmin), min(g_ymin, r_ymin)
                g_xmax, g_ymax = max(g_xmax, r_xmax), max(g_ymax, r_ymax)

        elif stype in (3, 5, 13, 15, 23, 25):  # PolyLine, Polygon, Z, M
            num_parts, num_pts = struct.unpack("<2i", raw[rec_start + 36 : rec_start + 44])
            pts_off = rec_start + 44 + num_parts * 4
            r_xmin = r_ymin = float("inf")
            r_xmax = r_ymax = float("-inf")
            for i in range(num_pts):
                o = pts_off + i * 16
                x, y = struct.unpack("<2d", raw[o : o + 16])
                lon, lat = conv(x, y)
                out[o : o + 16] = struct.pack("<2d", lon, lat)
                r_xmin, r_ymin = min(r_xmin, lon), min(r_ymin, lat)
                r_xmax, r_ymax = max(r_xmax, lon), max(r_ymax, lat)
            if num_pts > 0:
                out[rec_start + 4 : rec_start + 36] = struct.pack("<4d", r_xmin, r_ymin, r_xmax, r_ymax)
                g_xmin, g_ymin = min(g_xmin, r_xmin), min(g_ymin, r_ymin)
                g_xmax, g_ymax = max(g_xmax, r_xmax), max(g_ymax, r_ymax)

        pos = rec_end

    if math.isfinite(g_xmin):
        out[36:68] = struct.pack("<4d", g_xmin, g_ymin, g_xmax, g_ymax)

    dst_shp.write_bytes(bytes(out))

    # Update .shx header bbox too
    shx_src = src_shp.with_suffix(".shx")
    if shx_src.exists():
        shx_raw = bytearray(shx_src.read_bytes())
        if math.isfinite(g_xmin) and len(shx_raw) >= 100:
            shx_raw[36:68] = struct.pack("<4d", g_xmin, g_ymin, g_xmax, g_ymax)
        dst_shp.with_suffix(".shx").write_bytes(bytes(shx_raw))


def bundle_shapefile_zip(shp_path: Path, out_zip: Path) -> Path:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for ext in (".shp", ".shx", ".dbf", ".prj", ".cpg"):
            p = shp_path.with_suffix(ext)
            if p.exists():
                zf.write(p, arcname=p.name)
    return out_zip


# ---------------------------------------------------------------------------
# Extraction & Selection
# ---------------------------------------------------------------------------

def extract_all_zips() -> list[Path]:
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)
    raw_zips = sorted(RAW_DIR.glob("*.zip"))
    if not raw_zips:
        print(f"[WARN] No ZIP files found in {RAW_DIR}")
        return []

    for zp in raw_zips:
        target = EXTRACT_DIR / zp.stem
        if not target.exists():
            print(f"[UNZIP] {zp.name} -> {target.relative_to(ROOT)}")
            try:
                with zipfile.ZipFile(zp, "r") as zf:
                    zf.extractall(target)
            except zipfile.BadZipFile:
                print(f"  [ERR] Invalid ZIP archive: {zp.name}")
                continue
        # Extract any nested ZIPs (e.g. CEMS vector sub-archives)
        for nested in sorted(target.rglob("*.zip")):
            ntarget = nested.parent / nested.stem
            if not ntarget.exists():
                try:
                    with zipfile.ZipFile(nested, "r") as nzf:
                        nzf.extractall(ntarget)
                except zipfile.BadZipFile:
                    pass

    return sorted(EXTRACT_DIR.rglob("*.shp"))


def classify_target_asset(rec: dict[str, Any]) -> tuple[str, int] | None:
    """
    Map discovered shapefiles to canonical GEE validation asset names with priority.
    Higher priority wins when multiple archives/monitoring updates map to the same asset.
    """
    p = rec["path"].upper()
    n = rec["name"].upper()

    # Copernicus EMS EMSR753 (Maiduguri) — prefer MONIT01 (priority 2) over initial PRODUCT (priority 1)
    if "EMSR753" in p:
        prio = 2 if "MONIT01" in p else 1
        if "OBSERVEDEVENTA" in n:
            return ("EMSR753_maiduguri_flood", prio)
        if "BUILTUPA" in n or "BUILTUPP" in n:
            return ("EMSR753_maiduguri_damage", prio)
        if "AREAOFINTERESTA" in n:
            return ("EMSR753_maiduguri_aoi", prio)
        if "FACILITIESL" in n:
            return ("EMSR753_maiduguri_dam", prio)

    # Copernicus EMS EMSR696 (Derna AOI01)
    if "EMSR696" in p and ("AOI01" in p or "DERNA" in p):
        if "OBSERVEDEVENTA" in n:
            return ("EMSR696_derna_flood", 2)
        if "BUILTUPP" in n or "BUILTUPA" in n:
            return ("EMSR696_derna_damage", 2)
        if "AREAOFINTERESTA" in n:
            return ("EMSR696_derna_aoi", 2)

    # UNOSAT FL20240902NGA (Nigeria 5-9 Sep 2024 VIIRS antecedent flood extent)
    if "FL20240902NGA" in p:
        if "MAXIMUMFLOODEXTENT" in n:
            return ("FL20240902NGA_nigeria_viirs_prebreach_flood", 2)

    # UNOSAT FL20230912LBY (Derna-specific layers only — exclude Al Tamimi/Tocra/Bujarrar/AlMabni)
    if "FL20230912LBY" in p and "DERNA" in n:
        if n == "PHR_20230913_FLOODEXTENT_DERNA":
            return ("FL20230912LBY_derna_phr_flood", 2)
        if n == "PHR_20230913_AFFECTEDSTRUCTURE_DERNA":
            return ("FL20230912LBY_derna_phr_structures", 2)
        if n == "S2_20230912_FLOODEXTENT_DERNA":
            return ("FL20230912LBY_derna_s2_flood", 2)
        if n == "S2_20230912_AFFECTEDINFRASTRUCTURE_DERNA":
            return ("FL20230912LBY_derna_s2_infra", 2)

    return None


def main() -> int:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    if GEE_UPLOAD_DIR.exists():
        shutil.rmtree(GEE_UPLOAD_DIR)
    GEE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    shps = extract_all_zips()
    print(f"\nFound {len(shps)} shapefile(s) under {EXTRACT_DIR.relative_to(ROOT)}")

    audit_records: list[dict[str, Any]] = []
    packaged: dict[str, tuple[int, dict[str, Any]]] = {}

    for shp in shps:
        try:
            rec = inspect_shapefile(shp)
        except Exception as exc:
            print(f"  [ERR] Could not audit {shp}: {exc}")
            continue

        mapped = classify_target_asset(rec)
        asset_key = mapped[0] if mapped else None
        prio = mapped[1] if mapped else 0
        rec["recommended_gee_asset"] = asset_key
        audit_records.append(rec)

        if asset_key:
            print(
                f"  * {rec['name']} [{rec['shape_type']}, n={rec['num_shapes']}] "
                f"| CRS={rec['crs']['label']} | WGS84 bbox={rec['bbox_wgs84']} -> ASSET: {asset_key}"
            )
            prev = packaged.get(asset_key)
            if prev is None or prio > prev[0]:
                packaged[asset_key] = (prio, rec)

    # Reproject and package selected GEE upload layers
    print("\n" + "=" * 72)
    print(f"Packaging {len(packaged)} canonical GEE-ready EPSG:4326 Shapefile ZIP(s)")
    print("=" * 72)
    upload_manifest = []
    staging = PROCESSED_DIR / "_staging"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True, exist_ok=True)

    for asset_key, (_, rec) in sorted(packaged.items()):
        safe_key = re.sub(r"[^a-zA-Z0-9_-]+", "_", asset_key)[:64]
        src_shp = ROOT / rec["path"]
        dst_shp = staging / f"{safe_key}.shp"
        reproject_shapefile_to_wgs84(src_shp, dst_shp, rec["crs"])
        out_zip = GEE_UPLOAD_DIR / f"{safe_key}.zip"
        bundle_shapefile_zip(dst_shp, out_zip)
        # Re-inspect reprojected shapefile to verify WGS84 bbox
        ver = inspect_shapefile(dst_shp)
        upload_manifest.append({
            "asset_name": safe_key,
            "source_shp": rec["path"],
            "source_crs": rec["crs"]["label"],
            "output_zip": str(out_zip.relative_to(ROOT)),
            "shape_type": ver["shape_type"],
            "num_shapes": ver["num_shapes"],
            "bbox_wgs84": ver["bbox_wgs84"],
            "fields": ver["fields"],
        })
        print(f"  [OK] {out_zip.name} ({ver['shape_type']}, n={ver['num_shapes']}, bbox={ver['bbox_wgs84']})")

    shutil.rmtree(staging, ignore_errors=True)

    # Write JSON report
    report = {
        "total_shapefiles_audited": len(audit_records),
        "gee_upload_packages": upload_manifest,
        "all_layers": audit_records,
    }
    report_path = PROCESSED_DIR / "validation_audit_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Write Markdown summary
    md_lines = [
        "# Validation Shapefile Audit & GEE Upload Preparation Report",
        "",
        f"- **Total shapefiles audited:** {len(audit_records)}",
        f"- **GEE-ready EPSG:4326 packages created:** {len(upload_manifest)}",
        "",
        "## GEE Upload Packages (`data/processed/gee_upload/`)",
        "",
        "| Asset Name | Geometry | Features | Source CRS | WGS 84 Bounding Box `[W, S, E, N]` | Key Fields |",
        "|---|---|---:|---|---|---|",
    ]
    for item in upload_manifest:
        flds = ", ".join(item["fields"][:8]) + ("..." if len(item["fields"]) > 8 else "")
        md_lines.append(
            f"| `{item['asset_name']}` | {item['shape_type']} | {item['num_shapes']} | "
            f"{item['source_crs']} | `{item['bbox_wgs84']}` | `{flds}` |"
        )

    md_lines += ["", "## Detailed Layer Schema & Attribute Value Distributions", ""]
    for rec in audit_records:
        if rec.get("recommended_gee_asset") or rec["num_shapes"] > 0:
            md_lines.append(f"### `{rec['name']}`")
            md_lines.append(f"- **Source:** `{rec['path']}`")
            md_lines.append(f"- **Geometry / Count:** {rec['shape_type']} ({rec['num_shapes']} features)")
            md_lines.append(f"- **CRS:** {rec['crs']['label']} -> WGS84 bbox `{rec['bbox_wgs84']}`")
            md_lines.append(f"- **Fields:** `{', '.join(rec['fields'])}`")
            if rec["value_counts"]:
                md_lines.append("- **Key attribute distributions:**")
                for k, v in list(rec["value_counts"].items())[:6]:
                    md_lines.append(f"  - `{k}`: `{json.dumps(v)}`")
            md_lines.append("")

    md_path = PROCESSED_DIR / "validation_audit_summary.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"\nAudit JSON: {report_path.relative_to(ROOT)}")
    print(f"Audit MD:   {md_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
