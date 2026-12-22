#!/usr/bin/env python3
"""
Download independent operational validation shapefiles for the
Africa Dam-Failure & Extreme-Rainfall Cascading Flood Hazards (GEE) study.

Targets:
  1. Copernicus EMS Rapid Mapping Dashboard API:
     - EMSR753 (Maiduguri / Borno, Nigeria — Sep 2024)
     - EMSR696 (Derna / North-Eastern Libya — Sep 2023, AOI01 Derna)
  2. UNOSAT / HDX CKAN API:
     - FL20240902NGA (Nigeria / Maiduguri / Borno Sep 2024 flood extents)
     - FL20230912LBY (Derna City, City Centre, and Dams Sep 2023 impact)

Outputs:
  - Raw ZIP archives saved to data/raw/
  - Provenance manifest written to data/raw/download_manifest.json
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
MANIFEST_PATH = RAW_DIR / "download_manifest.json"

HEADERS = {
    "User-Agent": "AfricaDamFloodCascadesResearch/1.0 (academic validation downloader)",
    "Accept": "application/json, */*",
}

TIMEOUT = (15, 45)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dest: Path, label: str, max_mb: int = 120) -> dict[str, Any]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        print(f"  [SKIP] Already exists: {dest.name} ({dest.stat().st_size:,} bytes)", flush=True)
        return {
            "label": label,
            "url": url,
            "file": str(dest.relative_to(ROOT)),
            "bytes": dest.stat().st_size,
            "sha256": sha256_file(dest),
            "status": "cached",
        }

    print(f"  [GET]  {label}\n         {url} -> {dest.name}", flush=True)
    with requests.get(url, headers=HEADERS, stream=True, timeout=TIMEOUT, allow_redirects=True) as r:
        r.raise_for_status()
        ct = r.headers.get("Content-Type", "")
        cl = r.headers.get("Content-Length")
        if cl and int(cl) > max_mb * 1024 * 1024:
            print(f"         [SKIP] File too large ({int(cl)/1e6:.1f} MB > {max_mb} MB limit)", flush=True)
            return {"label": label, "url": url, "status": "skipped_large", "bytes": int(cl)}

        tmp = dest.with_suffix(dest.suffix + ".part")
        total = 0
        with tmp.open("wb") as f:
            for chunk in r.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
                    total += len(chunk)
        tmp.replace(dest)
        print(f"         Saved {total:,} bytes (Content-Type: {ct})", flush=True)
        return {
            "label": label,
            "url": url,
            "final_url": r.url,
            "file": str(dest.relative_to(ROOT)),
            "bytes": total,
            "content_type": ct,
            "sha256": sha256_file(dest),
            "status": "downloaded",
        }


def inspect_cems_activation(code: str) -> dict[str, Any]:
    """Query the Copernicus EMS Rapid Mapping Dashboard API for full AOI/product links."""
    candidates = [
        f"https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code={code}",
        f"https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations-info/?code={code}",
    ]
    last_err = None
    for url in candidates:
        try:
            r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            if r.status_code == 200 and r.text.strip().startswith(("{", "[")):
                print(f"[CEMS] API hit for {code}: {url}", flush=True)
                return {"api_url": url, "data": r.json()}
            print(f"[CEMS] {url} -> HTTP {r.status_code}", flush=True)
        except Exception as exc:
            last_err = exc
            print(f"[CEMS] {url} failed: {exc}", flush=True)
    raise RuntimeError(f"Could not query CEMS dashboard API for {code}: {last_err}")


def extract_cems_zip_urls(obj: Any, found: list[tuple[str, str]] | None = None, path: str = "") -> list[tuple[str, str]]:
    if found is None:
        found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            extract_cems_zip_urls(v, found, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            extract_cems_zip_urls(item, found, f"{path}[{i}]")
    elif isinstance(obj, str):
        if ".zip" in obj.lower() and (obj.startswith("http") or obj.startswith("/")):
            u = obj if obj.startswith("http") else f"https://rapidmapping.emergency.copernicus.eu{obj}"
            found.append((path, u))
    return found


def download_cems(code: str, aoi_filter: str | None = None) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        info = inspect_cems_activation(code)
    except Exception as exc:
        print(f"[WARN] CEMS API query failed for {code}: {exc}", flush=True)
        return [{"label": f"CEMS {code}", "status": "error", "error": str(exc)}]

    meta_path = RAW_DIR / f"{code}_dashboard_metadata.json"
    meta_path.write_text(json.dumps(info["data"], indent=2), encoding="utf-8")

    urls = extract_cems_zip_urls(info["data"])
    seen: set[str] = set()
    unique_urls: list[tuple[str, str]] = []
    for key_path, u in urls:
        if u not in seen:
            seen.add(u)
            unique_urls.append((key_path, u))

    print(f"[CEMS] {code}: discovered {len(unique_urls)} ZIP URL(s)", flush=True)
    selected: list[tuple[str, str, str]] = []
    for key_path, u in unique_urls:
        fname = os.path.basename(urlparse(u).path)
        u_up = (fname + " " + key_path).upper()
        if aoi_filter and aoi_filter.upper() not in u_up:
            continue
        # Only vector packages (not PDF/JPEG/raster-only if separable)
        if any(tok in u_up for tok in ("VECTOR", "_VEC", "RTP", "DEL", "GRA", "MONIT")):
            if not any(bad in u_up for bad in ("RASTER", "JPEG", "PDF", "PRINT")):
                selected.append((key_path, u, fname))

    if not selected:
        for key_path, u in unique_urls[:20]:
            print(f"       candidate [{key_path}]: {u}", flush=True)
        return [{"label": f"CEMS {code}", "status": "no_vector_match", "candidate_count": len(unique_urls)}]

    print(f"[CEMS] {code}: downloading {len(selected)} vector package(s)", flush=True)
    for key_path, u, fname in selected:
        safe_name = fname if fname.lower().endswith(".zip") else f"{code}_{len(records)+1}.zip"
        try:
            records.append(download_file(u, RAW_DIR / safe_name, f"CEMS {code} ({fname})"))
        except Exception as exc:
            print(f"  [ERR] Failed {u}: {exc}", flush=True)
            records.append({"label": f"CEMS {code}", "url": u, "status": "error", "error": str(exc)})
    return records


def query_hdx(query: str, rows: int = 30) -> list[dict[str, Any]]:
    url = "https://data.humdata.org/api/3/action/package_search"
    r = requests.get(url, params={"q": query, "rows": rows}, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json().get("result", {}).get("results", [])


def download_hdx_event(
    glide: str,
    keywords: tuple[str, ...],
    exclude_keywords: tuple[str, ...] = (),
    max_files: int = 8,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    print(f"\n[HDX] Querying {glide} ...", flush=True)
    try:
        pkgs = query_hdx(f"organization:unosat {glide}", rows=30)
        if not pkgs:
            pkgs = query_hdx(glide, rows=30)
    except Exception as exc:
        print(f"[WARN] HDX search failed for {glide}: {exc}", flush=True)
        return [{"label": f"HDX {glide}", "status": "error", "error": str(exc)}]

    print(f"[HDX] Found {len(pkgs)} package(s) for {glide}", flush=True)
    catalog = []
    downloaded_count = 0

    for p in pkgs:
        name = p.get("name", "")
        title = p.get("title", "")
        res_list = p.get("resources", [])
        shp_res = []
        for res in res_list:
            rname = res.get("name", "") or ""
            rfmt = res.get("format", "") or ""
            rurl = res.get("url", "") or ""
            combo = f"{rname} {rfmt} {rurl}".upper()
            if ("SHP" in combo or "SHAPEFILE" in combo) and ".ZIP" in combo:
                shp_res.append({"name": rname, "format": rfmt, "url": rurl})
        catalog.append({"name": name, "title": title, "shp_resources": shp_res})
        print(f"  - {name}: {title} ({len(shp_res)} SHP zip)", flush=True)

    (RAW_DIR / f"hdx_{glide}_catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")

    for item in catalog:
        if downloaded_count >= max_files:
            break
        t_low = f"{item['title']} {item['name']}".lower()
        if keywords and not any(kw in t_low for kw in keywords):
            continue
        if exclude_keywords and any(ex in t_low for ex in exclude_keywords):
            continue
        for res in item["shp_resources"]:
            if downloaded_count >= max_files:
                break
            url = res["url"]
            slug = re.sub(r"[^a-zA-Z0-9_.-]+", "_", f"{glide}_{item['name']}")[:90] + ".zip"
            try:
                rec = download_file(url, RAW_DIR / slug, f"HDX {item['title']}")
                records.append(rec)
                if rec.get("status") in ("downloaded", "cached"):
                    downloaded_count += 1
            except Exception as exc:
                print(f"  [WARN] Failed {url}: {exc}", flush=True)
                records.append({"label": item["title"], "url": url, "status": "error", "error": str(exc)})

    return records


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    all_records: list[dict[str, Any]] = []

    print("=" * 72, flush=True)
    print("1. Downloading Copernicus EMS Rapid Mapping Vector Packages", flush=True)
    print("=" * 72, flush=True)
    all_records.extend(download_cems("EMSR753"))
    all_records.extend(download_cems("EMSR696", aoi_filter="AOI01"))

    print("\n" + "=" * 72, flush=True)
    print("2. Downloading UNOSAT / HDX Validation Shapefiles", flush=True)
    print("=" * 72, flush=True)
    # Derna 2023 via HDX (specifically Derna Dams, Derna City, Derna City Centre)
    all_records.extend(
        download_hdx_event(
            "FL20230912LBY",
            keywords=("derna-dams", "derna-city"),
            exclude_keywords=("al-tamimi", "albayda", "susa", "benghazi", "night-time", "power-supply"),
            max_files=4,
        )
    )
    # Nigeria / Maiduguri 2024 via HDX
    all_records.extend(
        download_hdx_event(
            "FL20240902NGA",
            keywords=("maiduguri", "borno", "5-to-9-september", "10-to", "live-web-map", "september-2024"),
            exclude_keywords=("dikwa",),
            max_files=6,
        )
    )

    manifest = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "downloads": all_records,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("\n" + "=" * 72, flush=True)
    print(f"Manifest written to: {MANIFEST_PATH}", flush=True)
    ok = sum(1 for r in all_records if r.get("status") in ("downloaded", "cached"))
    err = sum(1 for r in all_records if r.get("status") not in ("downloaded", "cached"))
    print(f"Summary: {ok} succeeded, {err} warnings/errors", flush=True)
    return 0 if ok > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
