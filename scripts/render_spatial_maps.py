#!/usr/bin/env python3
"""
Render publication-grade 300-DPI framed cartographic spatial maps directly from
exported Google Earth Engine BigTIFFs + HydroBASINS GeoJSON + audited Copernicus
EMS & UNOSAT validation shapefiles.

Zero external Python dependencies:
  - Decodes BigTIFF LZW tiles natively via system libtiff.so.6 (ctypes)
  - Reads ESRI shapefiles (.shp) & HydroBASINS CSV (.geo) in pure Python
  - Composites raster layers + true vector overlays inside crisp SVG cartographic
    frames (lat/lon graticules, metric scale bars, north arrows, legends)
  - Renders SVGs to anti-aliased high-DPI PNGs via librsvg-2 + libcairo

Outputs in figures/:
  - fig1_study_areas_and_susceptibility.{svg,png}
  - fig4_multisensor_cascade_maps.{svg,png}
  - fig5_pcufz_hazard_and_hotspots.{svg,png}
"""

from __future__ import annotations

import base64
import csv
import ctypes
import json
import math
import struct
import sys
import zlib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "outputs"
EXT_DIR = ROOT / "data" / "extracted"
FIG_DIR = ROOT / "figures"

# ---------------------------------------------------------------------------
# Native libtiff.so.6 + librsvg-2 + libcairo bindings
# ---------------------------------------------------------------------------

_LIBTIFF = ctypes.CDLL("libtiff.so.6")
_LIBTIFF.TIFFSetWarningHandler.argtypes = [ctypes.c_void_p]
_LIBTIFF.TIFFSetWarningHandler.restype = ctypes.c_void_p
_LIBTIFF.TIFFSetWarningHandler(None)  # silence GeoTIFF custom-tag warnings

_LIBTIFF.TIFFOpen.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
_LIBTIFF.TIFFOpen.restype = ctypes.c_void_p
_LIBTIFF.TIFFClose.argtypes = [ctypes.c_void_p]
_LIBTIFF.TIFFTileSize.argtypes = [ctypes.c_void_p]
_LIBTIFF.TIFFTileSize.restype = ctypes.c_ssize_t
_LIBTIFF.TIFFReadEncodedTile.argtypes = [
    ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_ssize_t
]
_LIBTIFF.TIFFReadEncodedTile.restype = ctypes.c_ssize_t


class _RsvgRectangle(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_double),
        ("y", ctypes.c_double),
        ("width", ctypes.c_double),
        ("height", ctypes.c_double),
    ]


_CAIRO = ctypes.CDLL("libcairo.so.2")
_RSVG = ctypes.CDLL("librsvg-2.so.2")
_RSVG.rsvg_handle_new_from_data.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_void_p)]
_RSVG.rsvg_handle_new_from_data.restype = ctypes.c_void_p
_RSVG.rsvg_handle_render_document.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(_RsvgRectangle), ctypes.POINTER(ctypes.c_void_p)]
_RSVG.rsvg_handle_render_document.restype = ctypes.c_int
_CAIRO.cairo_image_surface_create.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
_CAIRO.cairo_image_surface_create.restype = ctypes.c_void_p
_CAIRO.cairo_create.argtypes = [ctypes.c_void_p]
_CAIRO.cairo_create.restype = ctypes.c_void_p
_CAIRO.cairo_scale.argtypes = [ctypes.c_void_p, ctypes.c_double, ctypes.c_double]
_CAIRO.cairo_surface_write_to_png.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
_CAIRO.cairo_surface_write_to_png.restype = ctypes.c_int
_CAIRO.cairo_destroy.argtypes = [ctypes.c_void_p]
_CAIRO.cairo_surface_destroy.argtypes = [ctypes.c_void_p]


def save_svg_and_png(svg_text: str, stem: str, width: int, height: int, scale: float = 2.0) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    svg_path = FIG_DIR / f"{stem}.svg"
    png_path = FIG_DIR / f"{stem}.png"
    svg_bytes = svg_text.encode("utf-8")
    svg_path.write_bytes(svg_bytes)

    err = ctypes.c_void_p(0)
    handle = _RSVG.rsvg_handle_new_from_data(svg_bytes, len(svg_bytes), ctypes.byref(err))
    if not handle:
        raise RuntimeError(f"rsvg failed to parse {svg_path.name}")
    pw, ph = int(round(width * scale)), int(round(height * scale))
    surf = _CAIRO.cairo_image_surface_create(0, pw, ph)
    cr = _CAIRO.cairo_create(surf)
    _CAIRO.cairo_scale(cr, scale, scale)
    vp = _RsvgRectangle(0.0, 0.0, float(width), float(height))
    ok = _RSVG.rsvg_handle_render_document(handle, cr, ctypes.byref(vp), ctypes.byref(err))
    st = _CAIRO.cairo_surface_write_to_png(surf, str(png_path).encode("utf-8"))
    _CAIRO.cairo_destroy(cr)
    _CAIRO.cairo_surface_destroy(surf)
    if not ok or st != 0:
        raise RuntimeError(f"cairo/rsvg render failed for {stem}")
    print(f"  [OK] {png_path.relative_to(ROOT)} ({pw}x{ph} px)")


# ---------------------------------------------------------------------------
# Pure-Python PNG Encoder (RGBA/RGB bytearray -> base64 data URI)
# ---------------------------------------------------------------------------

def encode_rgb_png_data_uri(rgb: bytearray, w: int, h: int) -> str:
    stride = w * 3
    raw = bytearray((stride + 1) * h)
    for y in range(h):
        raw[y * (stride + 1)] = 0  # filter type None
        raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)] = rgb[y * stride : (y + 1) * stride]

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)  # 8-bit RGB
    idat = zlib.compress(bytes(raw), level=6)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


# ---------------------------------------------------------------------------
# Fast BigTIFF Window Sampler (via libtiff.so.6 tiled reads + tile cache)
# ---------------------------------------------------------------------------

class GeoTiffSampler:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._parse_header()
        self._tif = _LIBTIFF.TIFFOpen(str(path).encode("utf-8"), b"r")
        if not self._tif:
            raise RuntimeError(f"TIFFOpen failed: {path}")
        self.tile_bytes = _LIBTIFF.TIFFTileSize(self._tif)
        self.tiles_across = (self.w + self.tw - 1) // self.tw
        self._cache: dict[int, bytes] = {}

    def _parse_header(self) -> None:
        with self.path.open("rb") as f:
            hdr = f.read(16)
            bo = "<" if hdr[:2] == b"II" else ">"
            magic = struct.unpack(bo + "H", hdr[2:4])[0]
            if magic == 43:
                ifd_off = struct.unpack(bo + "Q", hdr[8:16])[0]
                f.seek(ifd_off)
                n_entries = struct.unpack(bo + "Q", f.read(8))[0]
                raw_ifd = f.read(n_entries * 20)
                esize, ilim, voff_rel = 20, 8, 12
            else:
                ifd_off = struct.unpack(bo + "I", hdr[4:8])[0]
                f.seek(ifd_off)
                n_entries = struct.unpack(bo + "H", f.read(2))[0]
                raw_ifd = f.read(n_entries * 12)
                esize, ilim, voff_rel = 12, 4, 8

            type_sizes = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 11: 4, 12: 8, 16: 8}
            type_fmts = {1: "B", 3: "H", 4: "I", 11: "f", 12: "d", 16: "Q"}
            tags: dict[int, Any] = {}
            for i in range(n_entries):
                e = raw_ifd[i * esize : (i + 1) * esize]
                if magic == 43:
                    tag, typ, cnt, voff = struct.unpack(bo + "HHQQ", e)
                else:
                    tag, typ, cnt, voff = struct.unpack(bo + "HHII", e)
                if cnt == 0 or typ not in type_fmts:
                    continue
                sz = type_sizes[typ] * cnt
                if sz <= ilim:
                    raw = e[voff_rel : voff_rel + sz]
                else:
                    f.seek(voff)
                    raw = f.read(sz)
                vals = struct.unpack(bo + str(cnt) + type_fmts[typ], raw)
                tags[tag] = vals if cnt > 1 else vals[0]

        self.w = int(tags[256])
        self.h = int(tags[257])
        self.spp = int(tags[277])
        bps = tags[258]
        self.bps = int(bps[0] if isinstance(bps, tuple) else bps)
        sf = tags.get(339, 1)
        self.sf = int(sf[0] if isinstance(sf, tuple) else sf)
        self.tw = int(tags[322])
        self.th = int(tags[323])
        scale = tags[33550]
        tie = tags[33922]
        self.x0 = float(tie[3])
        self.y0 = float(tie[4])
        self.dx = float(scale[0])
        self.dy = float(scale[1])
        self.is_float = (self.sf == 3 and self.bps == 32)
        self.bytes_per_px = self.spp * (self.bps // 8)

    def _get_tile(self, tx: int, ty: int) -> bytes:
        tid = ty * self.tiles_across + tx
        data = self._cache.get(tid)
        if data is None:
            buf = ctypes.create_string_buffer(self.tile_bytes)
            _LIBTIFF.TIFFReadEncodedTile(self._tif, tid, buf, self.tile_bytes)
            data = buf.raw
            # Cap cache to avoid excess RAM
            if len(self._cache) > 120:
                self._cache.clear()
            self._cache[tid] = data
        return data

    def sample_grid_byte(self, bbox: tuple[float, float, float, float], out_w: int, out_h: int, bands: list[int]) -> list[bytearray]:
        """Sample uint8 bands onto (out_w, out_h) covering bbox (W, S, E, N)."""
        w_lon, s_lat, e_lon, n_lat = bbox
        xs = [int((w_lon + (ix + 0.5) / out_w * (e_lon - w_lon) - self.x0) / self.dx) for ix in range(out_w)]
        ys = [int((self.y0 - (n_lat - (iy + 0.5) / out_h * (n_lat - s_lat))) / self.dy) for iy in range(out_h)]
        outs = [bytearray(out_w * out_h) for _ in bands]
        spp = self.spp
        tw, th = self.tw, self.th

        for iy, py in enumerate(ys):
            if py < 0 or py >= self.h:
                continue
            ty, ly = divmod(py, th)
            row_off = iy * out_w
            tile_row_base = ly * tw * spp
            for ix, px in enumerate(xs):
                if px < 0 or px >= self.w:
                    continue
                tx, lx = divmod(px, tw)
                tile = self._get_tile(tx, ty)
                base = tile_row_base + lx * spp
                for bi, bidx in enumerate(bands):
                    outs[bi][row_off + ix] = tile[base + bidx]
        return outs

    def sample_grid_float(self, bbox: tuple[float, float, float, float], out_w: int, out_h: int, band: int) -> list[float]:
        """Sample a single float32 band onto (out_w, out_h) covering bbox (W, S, E, N)."""
        w_lon, s_lat, e_lon, n_lat = bbox
        xs = [int((w_lon + (ix + 0.5) / out_w * (e_lon - w_lon) - self.x0) / self.dx) for ix in range(out_w)]
        ys = [int((self.y0 - (n_lat - (iy + 0.5) / out_h * (n_lat - s_lat))) / self.dy) for iy in range(out_h)]
        out = [float("nan")] * (out_w * out_h)
        spp = self.spp
        tw, th = self.tw, self.th
        unpack_f = struct.Struct("<f").unpack_from

        for iy, py in enumerate(ys):
            if py < 0 or py >= self.h:
                continue
            ty, ly = divmod(py, th)
            row_off = iy * out_w
            tile_row_base = ly * tw * spp * 4
            for ix, px in enumerate(xs):
                if px < 0 or px >= self.w:
                    continue
                tx, lx = divmod(px, tw)
                tile = self._get_tile(tx, ty)
                off = tile_row_base + (lx * spp + band) * 4
                out[row_off + ix] = unpack_f(tile, off)[0]
        return out

    def close(self) -> None:
        if self._tif:
            _LIBTIFF.TIFFClose(self._tif)
            self._tif = None


# ---------------------------------------------------------------------------
# Vector Readers (HydroBASINS CSV .geo + ESRI Shapefile polygons)
# ---------------------------------------------------------------------------

def load_hybas_polygons(csv_name: str) -> list[tuple[str, list[list[tuple[float, float]]], tuple[float, float]]]:
    """Return list of (HYBAS_ID, list_of_rings, (cx, cy)) from exported GEE CSV."""
    res = []
    with (OUT_DIR / csv_name).open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            geo = json.loads(r[".geo"])
            rings: list[list[tuple[float, float]]] = []
            if geo["type"] == "Polygon":
                for ring in geo["coordinates"]:
                    rings.append([(pt[0], pt[1]) for pt in ring])
            elif geo["type"] == "MultiPolygon":
                for poly in geo["coordinates"]:
                    for ring in poly:
                        rings.append([(pt[0], pt[1]) for pt in ring])
            all_pts = [pt for ring in rings for pt in ring]
            cx = sum(pt[0] for pt in all_pts) / max(len(all_pts), 1)
            cy = sum(pt[1] for pt in all_pts) / max(len(all_pts), 1)
            res.append((r["HYBAS_ID"], rings, (cx, cy)))
    return res


def load_shp_polygons(shp_path: Path) -> list[list[tuple[float, float]]]:
    """Read polygon rings from a WGS84 ESRI shapefile."""
    raw = shp_path.read_bytes()
    rings: list[list[tuple[float, float]]] = []
    pos = 100
    n = len(raw)
    while pos + 8 <= n:
        _, cw = struct.unpack(">2i", raw[pos : pos + 8])
        rs = pos + 8
        re_end = rs + cw * 2
        if re_end > n:
            break
        st = struct.unpack("<i", raw[rs : rs + 4])[0]
        if st in (5, 15, 25):
            nparts, npts = struct.unpack("<2i", raw[rs + 36 : rs + 44])
            parts = list(struct.unpack(f"<{nparts}i", raw[rs + 44 : rs + 44 + 4 * nparts]))
            parts.append(npts)
            pts_off = rs + 44 + 4 * nparts
            pts = struct.unpack(f"<{npts * 2}d", raw[pts_off : pts_off + npts * 16])
            for pi in range(nparts):
                s_idx, e_idx = parts[pi], parts[pi + 1]
                # Decimate ultra-dense vertices slightly for crisp SVG size (<0.00015 deg)
                ring = []
                last = None
                for k in range(s_idx, e_idx):
                    x, y = pts[2 * k], pts[2 * k + 1]
                    if last is None or abs(x - last[0]) + abs(y - last[1]) > 0.00018 or k == e_idx - 1:
                        ring.append((x, y))
                        last = (x, y)
                if len(ring) >= 3:
                    rings.append(ring)
        pos = re_end
    return rings


# ---------------------------------------------------------------------------
# Color Ramps & Cartographic Frame Helpers
# ---------------------------------------------------------------------------

def lerp_color(stops: list[tuple[float, tuple[int, int, int]]], val: float) -> tuple[int, int, int]:
    if val <= stops[0][0]:
        return stops[0][1]
    if val >= stops[-1][0]:
        return stops[-1][1]
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t0 <= val <= t1:
            f = (val - t0) / (t1 - t0)
            return (
                int(c0[0] + f * (c1[0] - c0[0])),
                int(c0[1] + f * (c1[1] - c0[1])),
                int(c0[2] + f * (c1[2] - c0[2])),
            )
    return stops[-1][1]


CRFCI_STOPS = [
    (0.15, (44, 123, 182)),   # deep blue (low)
    (0.35, (171, 217, 233)),  # sky blue
    (0.50, (255, 255, 191)),  # pale yellow
    (0.65, (253, 174, 97)),   # orange
    (0.82, (215, 25, 28)),    # crimson (very high)
]

PCUFZ_COLORS = {
    1: (50, 136, 189),   # Low Potential Hazard (steel blue)
    2: (254, 224, 139),  # Moderate Potential Hazard (amber)
    3: (244, 109, 67),   # High Potential Hazard (orange-red)
    4: (165, 0, 38),     # Very High Cascading Hotspot (dark crimson)
}

SOURCE_COLORS = {
    1: (31, 120, 180),   # SAR open water only (cobalt)
    2: (0, 188, 212),    # S2 optical water only (cyan)
    3: (8, 48, 107),     # SAR + S2 water agreement (navy)
    4: (227, 26, 28),    # Scour / mud / urban disruption (bright red)
}


def proj_pt(lon: float, lat: float, bbox: tuple[float, float, float, float], x0: float, y0: float, mw: float, mh: float) -> tuple[float, float]:
    w_lon, s_lat, e_lon, n_lat = bbox
    px = x0 + (lon - w_lon) / (e_lon - w_lon) * mw
    py = y0 + (n_lat - lat) / (n_lat - s_lat) * mh
    return (px, py)


def rings_to_svg_path(rings: list[list[tuple[float, float]]], bbox: tuple[float, float, float, float], x0: float, y0: float, mw: float, mh: float) -> str:
    segs = []
    for ring in rings:
        pts = [proj_pt(lon, lat, bbox, x0, y0, mw, mh) for lon, lat in ring]
        segs.append("M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z")
    return " ".join(segs)


def add_cartographic_frame(
    p: list[str],
    clip_id: str,
    x0: float, y0: float, mw: float, mh: float,
    bbox: tuple[float, float, float, float],
    title: str,
    scale_km: float,
    lon_step: float,
    lat_step: float,
    scale_pos: str = "bl",
) -> None:
    w_lon, s_lat, e_lon, n_lat = bbox
    p.append(f'<text x="{x0}" y="{y0 - 12}" class="ptitle">{title}</text>')
    p.append(f'<rect x="{x0}" y="{y0}" width="{mw}" height="{mh}" fill="none" stroke="#222222" stroke-width="1.3"/>')

    # Lat/Lon Graticule ticks
    lon = math.ceil(w_lon / lon_step) * lon_step
    while lon <= e_lon + 1e-6:
        px, _ = proj_pt(lon, s_lat, bbox, x0, y0, mw, mh)
        if x0 + 18 <= px <= x0 + mw - 18:
            p.append(f'<line x1="{px:.1f}" y1="{y0+mh}" x2="{px:.1f}" y2="{y0+mh+5}" stroke="#222" stroke-width="1"/>')
            p.append(f'<line x1="{px:.1f}" y1="{y0}" x2="{px:.1f}" y2="{y0+mh}" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6" stroke-dasharray="3,3"/>')
            p.append(f'<text x="{px:.1f}" y="{y0+mh+16}" text-anchor="middle" class="tick">{lon:.2f}°E</text>')
        lon += lon_step

    lat = math.ceil(s_lat / lat_step) * lat_step
    while lat <= n_lat + 1e-6:
        _, py = proj_pt(w_lon, lat, bbox, x0, y0, mw, mh)
        if y0 + 14 <= py <= y0 + mh - 14:
            p.append(f'<line x1="{x0-5}" y1="{py:.1f}" x2="{x0}" y2="{py:.1f}" stroke="#222" stroke-width="1"/>')
            p.append(f'<line x1="{x0}" y1="{py:.1f}" x2="{x0+mw}" y2="{py:.1f}" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6" stroke-dasharray="3,3"/>')
            p.append(f'<text x="{x0-8}" y="{py+3.5:.1f}" text-anchor="end" class="tick">{lat:.2f}°N</text>')
        lat += lat_step

    # Metric scale bar (bottom-left or top-left inside map)
    mid_lat = 0.5 * (s_lat + n_lat)
    deg_per_km = 1.0 / (111.32 * math.cos(math.radians(mid_lat)))
    bar_px = scale_km * deg_per_km / (e_lon - w_lon) * mw
    if scale_pos == "tl":
        sb_x, sb_y = x0 + 14, y0 + 22
    else:
        sb_x, sb_y = x0 + 14, y0 + mh - 28
    p.append(f'<rect x="{sb_x-6}" y="{sb_y-10}" width="{bar_px+26:.1f}" height="28" rx="3" fill="#ffffff" fill-opacity="0.88" stroke="#555" stroke-width="0.6"/>')
    p.append(f'<rect x="{sb_x}" y="{sb_y+4}" width="{bar_px/2:.1f}" height="5" fill="#111" stroke="#111" stroke-width="0.7"/>')
    p.append(f'<rect x="{sb_x+bar_px/2:.1f}" y="{sb_y+4}" width="{bar_px/2:.1f}" height="5" fill="#fff" stroke="#111" stroke-width="0.7"/>')
    p.append(f'<text x="{sb_x}" y="{sb_y+1}" class="tick" font-weight="700">0</text>')
    p.append(f'<text x="{sb_x+bar_px:.1f}" y="{sb_y+1}" text-anchor="middle" class="tick" font-weight="700">{scale_km:g} km</text>')

    # North arrow (top-right inside map)
    nx, ny = x0 + mw - 24, y0 + 28
    p.append(f'<circle cx="{nx}" cy="{ny}" r="14" fill="#ffffff" fill-opacity="0.86" stroke="#444" stroke-width="0.7"/>')
    p.append(f'<polygon points="{nx},{ny-10} {nx-5},{ny+6} {nx},{ny+2}" fill="#111"/>')
    p.append(f'<polygon points="{nx},{ny-10} {nx+5},{ny+6} {nx},{ny+2}" fill="#777"/>')
    p.append(f'<text x="{nx}" y="{ny-11}" text-anchor="middle" font-size="8.5" font-weight="700" fill="#111">N</text>')


def add_dam_marker(p: list[str], x: float, y: float, label: str, dx: float = 9, dy: float = -6, anchor: str = "start") -> None:
    p.append(f'<polygon points="{x:.1f},{y-7:.1f} {x-6.5:.1f},{y+5:.1f} {x+6.5:.1f},{y+5:.1f}" fill="#ffea00" stroke="#111111" stroke-width="1.5"/>')
    p.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anchor}" class="maplbl-halo">{label}</text>')
    p.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anchor}" class="maplbl">{label}</text>')


# ===========================================================================
# FIGURE 1: Study Areas & Coupled CRFCI Susceptibility (30 m)
# ===========================================================================

def build_fig1_susceptibility() -> None:
    W, H = 1280, 690
    mw, mh = 540, 500
    rw, rh = 540, 500

    # Maiduguri full-basin bbox & Derna full-basin bbox (matched aspect ratio ~ 1.08)
    m_bbox = (12.90, 11.33, 13.49, 12.04)  # 0.59 x 0.71 deg
    d_bbox = (22.02, 32.45, 22.93, 32.94)  # 0.91 x 0.49 deg -> cos(32.7)=0.84 -> aspect ~1.56

    # Match each panel aspect cleanly: Maiduguri left (480x500), Derna right (580x375 centered vertically)
    m_pos = (68, 86, 480, 500)
    d_pos = (636, 148, 595, 376)

    def render_crfci_uri(rgb_tif: Path, crfci_tif: Path, bbox: tuple[float, float, float, float], pw: int, ph: int) -> str:
        s_rgb = GeoTiffSampler(rgb_tif)
        s_cr = GeoTiffSampler(crfci_tif)
        r_b, g_b, b_b = s_rgb.sample_grid_byte(bbox, pw, ph, [0, 1, 2])
        crfci = s_cr.sample_grid_float(bbox, pw, ph, 1)  # band 1 = crfci_coupled
        s_rgb.close()
        s_cr.close()

        out = bytearray(pw * ph * 3)
        for i in range(pw * ph):
            v = crfci[i]
            rv, gv, bv = r_b[i], g_b[i], b_b[i]
            if math.isnan(v) or (rv == 0 and gv == 0 and bv == 0):
                out[3 * i : 3 * i + 3] = bytes((242, 245, 248))
            else:
                cr, cg, cb = lerp_color(CRFCI_STOPS, v)
                # Blend 72% CRFCI + 28% Sentinel-2 RGB hillshade/texture
                out[3 * i] = int(0.72 * cr + 0.28 * rv)
                out[3 * i + 1] = int(0.72 * cg + 0.28 * gv)
                out[3 * i + 2] = int(0.72 * cb + 0.28 * bv)
        return encode_rgb_png_data_uri(out, pw, ph)

    m_uri = render_crfci_uri(
        OUT_DIR / "NGA_MAIDUGURI_2024_S6_post_S2_RGB_30m.tif",
        OUT_DIR / "NGA_MAIDUGURI_2024_S2_CRFCI_30m.tif",
        m_bbox, m_pos[2], m_pos[3]
    )
    d_uri = render_crfci_uri(
        OUT_DIR / "LBY_DERNA_2023_S6_post_S2_RGB_30m.tif",
        OUT_DIR / "LBY_DERNA_2023_S2_CRFCI_30m.tif",
        d_bbox, d_pos[2], d_pos[3]
    )

    m_basins = load_hybas_polygons("NGA_MAIDUGURI_2024_S2_basin_susceptibility.csv")
    d_basins = load_hybas_polygons("LBY_DERNA_2023_S2_basin_susceptibility.csv")
    m_ems_aoi = load_shp_polygons(EXT_DIR / "EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_areaOfInterestA_v1.shp")
    d_ems_aoi = load_shp_polygons(EXT_DIR / "EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_areaOfInterestA_v1.shp")

    p: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<style>",
        "  text { font-family: 'DejaVu Sans', Arial, sans-serif; fill: #1a1a1a; }",
        "  .title { font-size: 16px; font-weight: 700; }",
        "  .ptitle { font-size: 12.5px; font-weight: 700; }",
        "  .tick { font-size: 9px; fill: #333; }",
        "  .legend { font-size: 10px; fill: #222; }",
        "  .maplbl-halo { font-size: 10px; font-weight: 700; fill: #ffffff; stroke: #ffffff; stroke-width: 3.2; stroke-linejoin: round; }",
        "  .maplbl { font-size: 10px; font-weight: 700; fill: #111111; }",
        "</style>",
        "<defs>",
        f'  <clipPath id="clipM"><rect x="{m_pos[0]}" y="{m_pos[1]}" width="{m_pos[2]}" height="{m_pos[3]}"/></clipPath>',
        f'  <clipPath id="clipD"><rect x="{d_pos[0]}" y="{d_pos[1]}" width="{d_pos[2]}" height="{d_pos[3]}"/></clipPath>',
        '  <linearGradient id="crfciGrad" x1="0%" y1="0%" x2="100%" y2="0%">',
        '    <stop offset="0%" stop-color="#2c7bb6"/><stop offset="28%" stop-color="#abd9e9"/>',
        '    <stop offset="52%" stop-color="#ffffbf"/><stop offset="76%" stop-color="#fdae61"/>',
        '    <stop offset="100%" stop-color="#d7191c"/>',
        "  </linearGradient>",
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{W/2}" y="30" text-anchor="middle" class="title">'
        'Study Areas &amp; Coupled Catchment Runoff–Flood Conditioning Index (CRFCI, 30 m)</text>',
    ]

    # --- Panel (a): Maiduguri ---
    mx, my, mw_m, mh_m = m_pos
    p.append(f'<g clip-path="url(#clipM)">')
    p.append(f'  <image x="{mx}" y="{my}" width="{mw_m}" height="{mh_m}" href="{m_uri}" preserveAspectRatio="none"/>')
    for hid, rings, _ in m_basins:
        dpath = rings_to_svg_path(rings, m_bbox, mx, my, mw_m, mh_m)
        p.append(f'  <path d="{dpath}" fill="none" stroke="#1f2937" stroke-width="0.9" stroke-opacity="0.78"/>')
    p.append(f'  <path d="{rings_to_svg_path(m_ems_aoi, m_bbox, mx, my, mw_m, mh_m)}" fill="none" stroke="#d81b60" stroke-width="1.9" stroke-dasharray="6,3"/>')
    # Alau Reservoir box
    rx1, ry1 = proj_pt(13.220, 11.735, m_bbox, mx, my, mw_m, mh_m)
    rx2, ry2 = proj_pt(13.335, 11.635, m_bbox, mx, my, mw_m, mh_m)
    p.append(f'  <rect x="{rx1:.1f}" y="{ry1:.1f}" width="{rx2-rx1:.1f}" height="{ry2-ry1:.1f}" fill="none" stroke="#00bcd4" stroke-width="1.6"/>')
    # Markers
    dx_a, dy_a = proj_pt(13.2791, 11.7229, m_bbox, mx, my, mw_m, mh_m)
    add_dam_marker(p, dx_a, dy_a, "Alau Dam", dx=9, dy=-4)
    ux_m, uy_m = proj_pt(13.1510, 11.8333, m_bbox, mx, my, mw_m, mh_m)
    p.append(f'  <circle cx="{ux_m:.1f}" cy="{uy_m:.1f}" r="4.5" fill="#111" stroke="#fff" stroke-width="1.4"/>')
    p.append(f'  <text x="{ux_m-8:.1f}" y="{uy_m-7:.1f}" text-anchor="end" class="maplbl-halo">Maiduguri</text>')
    p.append(f'  <text x="{ux_m-8:.1f}" y="{uy_m-7:.1f}" text-anchor="end" class="maplbl">Maiduguri</text>')
    p.append("</g>")
    add_cartographic_frame(p, "clipM", mx, my, mw_m, mh_m, m_bbox, "(a) Maiduguri / Ngadda River Basin, Nigeria (22 HydroBASINS L12)", 10, 0.15, 0.15)

    # --- Panel (b): Derna ---
    dx, dy, mw_d, mh_d = d_pos
    p.append(f'<g clip-path="url(#clipD)">')
    p.append(f'  <image x="{dx}" y="{dy}" width="{mw_d}" height="{mh_d}" href="{d_uri}" preserveAspectRatio="none"/>')
    for hid, rings, _ in d_basins:
        dpath = rings_to_svg_path(rings, d_bbox, dx, dy, mw_d, mh_d)
        p.append(f'  <path d="{dpath}" fill="none" stroke="#1f2937" stroke-width="0.9" stroke-opacity="0.78"/>')
    p.append(f'  <path d="{rings_to_svg_path(d_ems_aoi, d_bbox, dx, dy, mw_d, mh_d)}" fill="none" stroke="#d81b60" stroke-width="1.9" stroke-dasharray="6,3"/>')
    d1x, d1y = proj_pt(22.5771, 32.6594, d_bbox, dx, dy, mw_d, mh_d)
    d2x, d2y = proj_pt(22.6314, 32.7531, d_bbox, dx, dy, mw_d, mh_d)
    add_dam_marker(p, d1x, d1y, "Abu Mansour Dam", dx=-10, dy=15, anchor="end")
    add_dam_marker(p, d2x, d2y, "Al-Bilad Dam", dx=-10, dy=-6, anchor="end")
    ux_d, uy_d = proj_pt(22.6391, 32.7648, d_bbox, dx, dy, mw_d, mh_d)
    p.append(f'  <circle cx="{ux_d:.1f}" cy="{uy_d:.1f}" r="4.5" fill="#111" stroke="#fff" stroke-width="1.4"/>')
    p.append(f'  <text x="{ux_d+9:.1f}" y="{uy_d-4:.1f}" class="maplbl-halo">Derna City</text>')
    p.append(f'  <text x="{ux_d+9:.1f}" y="{uy_d-4:.1f}" class="maplbl">Derna City</text>')
    p.append("</g>")
    add_cartographic_frame(p, "clipD", dx, dy, mw_d, mh_d, d_bbox, "(b) Wadi Derna Basin &amp; Coast, Libya (10 HydroBASINS L12)", 15, 0.20, 0.15)

    # Bottom shared colorbar & vector legend
    ly = 626
    p.append(f'<rect x="70" y="{ly-12}" width="1140" height="52" rx="4" fill="#f8f9fa" stroke="#d0d7de"/>')
    p.append(f'<text x="86" y="{ly+6}" class="legend" font-weight="700">Coupled CRFCI (0–1):</text>')
    p.append(f'<rect x="214" y="{ly-5}" width="236" height="14" rx="2" fill="url(#crfciGrad)" stroke="#555" stroke-width="0.6"/>')
    p.append(f'<text x="214" y="{ly+22}" class="tick">0.15 (Low)</text>')
    p.append(f'<text x="332" y="{ly+22}" text-anchor="middle" class="tick">0.50 (Mod.)</text>')
    p.append(f'<text x="450" y="{ly+22}" text-anchor="end" class="tick">0.82+ (V. High)</text>')

    p.append(f'<line x1="478" y1="{ly+3}" x2="503" y2="{ly+3}" stroke="#1f2937" stroke-width="1.3"/><text x="510" y="{ly+7}" class="legend">HydroBASINS L12</text>')
    p.append(f'<line x1="628" y1="{ly+3}" x2="656" y2="{ly+3}" stroke="#d81b60" stroke-width="2" stroke-dasharray="6,3"/><text x="663" y="{ly+7}" class="legend">Copernicus EMS Validation AOI</text>')
    p.append(f'<rect x="862" y="{ly-3}" width="14" height="11" fill="none" stroke="#00bcd4" stroke-width="1.6"/><text x="883" y="{ly+7}" class="legend">Alau Reservoir Box</text>')
    p.append(f'<polygon points="1028,{ly-4} 1022,{ly+8} 1034,{ly+8}" fill="#ffea00" stroke="#111" stroke-width="1.3"/><text x="1042" y="{ly+7}" class="legend">Failed Dam (Verified)</text>')

    p.append("</svg>")
    save_svg_and_png("\n".join(p), "fig1_study_areas_and_susceptibility", W, H, scale=2.0)


# ===========================================================================
# FIGURE 4: High-Resolution (20 m) Multi-Sensor Cascade vs. EMS / UNOSAT
# ===========================================================================

def build_fig4_multisensor_zoom() -> None:
    W, H = 1280, 690
    # Zoom tightly onto the operational EMS validation corridors
    m_bbox = (13.095, 11.705, 13.315, 11.910)  # Maiduguri EMSR753 AOI + Alau Dam
    d_bbox = (22.545, 32.635, 22.695, 32.798)  # Wadi Derna dams -> coastal Derna City

    m_pos = (68, 86, 520, 495)
    d_pos = (676, 86, 520, 495)

    def render_source_uri(rgb_tif: Path, s3_tif: Path, bbox: tuple[float, float, float, float], pw: int, ph: int) -> str:
        s_rgb = GeoTiffSampler(rgb_tif)
        s_s3 = GeoTiffSampler(s3_tif)
        r_b, g_b, b_b = s_rgb.sample_grid_byte(bbox, pw, ph, [0, 1, 2])
        src = s_s3.sample_grid_byte(bbox, pw, ph, [6])[0]  # band 6 = cascade_source_code
        s_rgb.close()
        s_s3.close()

        out = bytearray(pw * ph * 3)
        for i in range(pw * ph):
            rv, gv, bv = r_b[i], g_b[i], b_b[i]
            # Slight grayscale/contrast lift on RGB background so flood/scour colors pop
            sc = src[i]
            if sc in SOURCE_COLORS:
                cr, cg, cb = SOURCE_COLORS[sc]
                out[3 * i] = int(0.84 * cr + 0.16 * rv)
                out[3 * i + 1] = int(0.84 * cg + 0.16 * gv)
                out[3 * i + 2] = int(0.84 * cb + 0.16 * bv)
            else:
                if rv == 0 and gv == 0 and bv == 0:
                    out[3 * i : 3 * i + 3] = bytes((232, 238, 244))
                else:
                    out[3 * i] = min(255, int(rv * 1.08 + 8))
                    out[3 * i + 1] = min(255, int(gv * 1.08 + 8))
                    out[3 * i + 2] = min(255, int(bv * 1.08 + 8))
        return encode_rgb_png_data_uri(out, pw, ph)

    m_uri = render_source_uri(
        OUT_DIR / "NGA_MAIDUGURI_2024_S6_post_S2_RGB_20m.tif",
        OUT_DIR / "NGA_MAIDUGURI_2024_S3_multisensor_20m.tif",
        m_bbox, m_pos[2], m_pos[3]
    )
    d_uri = render_source_uri(
        OUT_DIR / "LBY_DERNA_2023_S6_post_S2_RGB_20m.tif",
        OUT_DIR / "LBY_DERNA_2023_S3_multisensor_20m.tif",
        d_bbox, d_pos[2], d_pos[3]
    )

    m_ems_flood = load_shp_polygons(EXT_DIR / "EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_observedEventA_v1.shp")
    d_ems_flood = load_shp_polygons(EXT_DIR / "EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_observedEventA_v1.shp")
    d_phr_flood = load_shp_polygons(next(EXT_DIR.rglob("PHR_20230913_FloodExtent_Derna.shp")))

    p: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<style>",
        "  text { font-family: 'DejaVu Sans', Arial, sans-serif; fill: #1a1a1a; }",
        "  .title { font-size: 16px; font-weight: 700; }",
        "  .ptitle { font-size: 12.5px; font-weight: 700; }",
        "  .tick { font-size: 9px; fill: #333; }",
        "  .legend { font-size: 10px; fill: #222; }",
        "  .maplbl-halo { font-size: 10.5px; font-weight: 700; fill: #ffffff; stroke: #ffffff; stroke-width: 3.4; stroke-linejoin: round; }",
        "  .maplbl { font-size: 10.5px; font-weight: 700; fill: #111111; }",
        "</style>",
        "<defs>",
        f'  <clipPath id="clipM4"><rect x="{m_pos[0]}" y="{m_pos[1]}" width="{m_pos[2]}" height="{m_pos[3]}"/></clipPath>',
        f'  <clipPath id="clipD4"><rect x="{d_pos[0]}" y="{d_pos[1]}" width="{d_pos[2]}" height="{d_pos[3]}"/></clipPath>',
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{W/2}" y="30" text-anchor="middle" class="title">'
        'Multi-Sensor Flood &amp; Cascade Attribution (20 m) vs. Independent Crisis Footprints</text>',
    ]

    # --- Panel (a): Maiduguri ---
    mx, my, mw_m, mh_m = m_pos
    p.append('<g clip-path="url(#clipM4)">')
    p.append(f'  <image x="{mx}" y="{my}" width="{mw_m}" height="{mh_m}" href="{m_uri}" preserveAspectRatio="none"/>')
    p.append(f'  <path d="{rings_to_svg_path(m_ems_flood, m_bbox, mx, my, mw_m, mh_m)}" fill="none" stroke="#ff00ff" stroke-width="1.35" stroke-opacity="0.92"/>')
    dx_a, dy_a = proj_pt(13.2791, 11.7229, m_bbox, mx, my, mw_m, mh_m)
    add_dam_marker(p, dx_a, dy_a, "Alau Dam Breach", dx=-10, dy=15, anchor="end")
    ux_m, uy_m = proj_pt(13.1510, 11.8333, m_bbox, mx, my, mw_m, mh_m)
    p.append(f'  <text x="{ux_m-4:.1f}" y="{uy_m-8:.1f}" text-anchor="end" class="maplbl-halo">Maiduguri Core</text>')
    p.append(f'  <text x="{ux_m-4:.1f}" y="{uy_m-8:.1f}" text-anchor="end" class="maplbl">Maiduguri Core</text>')
    p.append("</g>")
    add_cartographic_frame(p, "clipM4", mx, my, mw_m, mh_m, m_bbox, "(a) Maiduguri Urban Corridor (20 m) vs. EMSR753 (F1 = 0.726)", 5, 0.05, 0.05)

    # --- Panel (b): Derna ---
    dx, dy, mw_d, mh_d = d_pos
    p.append('<g clip-path="url(#clipD4)">')
    p.append(f'  <image x="{dx}" y="{dy}" width="{mw_d}" height="{mh_d}" href="{d_uri}" preserveAspectRatio="none"/>')
    p.append(f'  <path d="{rings_to_svg_path(d_ems_flood, d_bbox, dx, dy, mw_d, mh_d)}" fill="none" stroke="#ff00ff" stroke-width="1.5" stroke-opacity="0.95"/>')
    p.append(f'  <path d="{rings_to_svg_path(d_phr_flood, d_bbox, dx, dy, mw_d, mh_d)}" fill="none" stroke="#00ff88" stroke-width="1.3" stroke-dasharray="4,2"/>')
    d1x, d1y = proj_pt(22.5771, 32.6594, d_bbox, dx, dy, mw_d, mh_d)
    d2x, d2y = proj_pt(22.6314, 32.7531, d_bbox, dx, dy, mw_d, mh_d)
    add_dam_marker(p, d1x, d1y, "Abu Mansour Dam", dx=10, dy=4)
    add_dam_marker(p, d2x, d2y, "Al-Bilad Dam", dx=-10, dy=12, anchor="end")
    ux_d, uy_d = proj_pt(22.6391, 32.7648, d_bbox, dx, dy, mw_d, mh_d)
    p.append(f'  <text x="{ux_d+10:.1f}" y="{uy_d-6:.1f}" class="maplbl-halo">Derna City</text>')
    p.append(f'  <text x="{ux_d+10:.1f}" y="{uy_d-6:.1f}" class="maplbl">Derna City</text>')
    p.append("</g>")
    add_cartographic_frame(p, "clipD4", dx, dy, mw_d, mh_d, d_bbox, "(b) Wadi Derna Surge Corridor (20 m) vs. EMSR696 &amp; UNOSAT PHR", 4, 0.04, 0.04, scale_pos="tl")

    # Bottom legend
    ly = 626
    p.append(f'<rect x="68" y="{ly-14}" width="1128" height="52" rx="4" fill="#f8f9fa" stroke="#d0d7de"/>')
    items = [
        ("#1f78b4", "SAR Open Water Only", 84),
        ("#00bcd4", "S2 Optical Water Only", 242),
        ("#08306b", "SAR + S2 Agreement", 408),
        ("#e31a1c", "S2 Scour / Mud &amp; SAR Urban Change", 568),
    ]
    for col, txt, ix in items:
        p.append(f'<rect x="{ix}" y="{ly-3}" width="13" height="11" rx="1.5" fill="{col}"/>')
        p.append(f'<text x="{ix+18}" y="{ly+6}" class="legend">{txt}</text>')

    p.append(f'<line x1="818" y1="{ly+2}" x2="844" y2="{ly+2}" stroke="#ff00ff" stroke-width="2"/><text x="850" y="{ly+6}" class="legend">Copernicus EMS Extent</text>')
    p.append(f'<line x1="1010" y1="{ly+2}" x2="1036" y2="{ly+2}" stroke="#00cc66" stroke-width="2" stroke-dasharray="4,2"/><text x="1042" y="{ly+6}" class="legend">UNOSAT PHR (Derna)</text>')
    p.append(
        f'<text x="{W/2}" y="{ly+28}" text-anchor="middle" class="tick">'
        'Background: Sentinel-2 post-event true-color composite (20 m). Urban red/cyan clusters inside Maiduguri highlight the SAR double-bounce gap recovered by the hybrid framework.</text>'
    )
    p.append("</svg>")
    save_svg_and_png("\n".join(p), "fig4_multisensor_cascade_maps", W, H, scale=2.0)


# ===========================================================================
# FIGURE 5: Potential Cascading Urban Flood Hazard Zones (PCUFZ, 30 m)
# ===========================================================================

def build_fig5_pcufz() -> None:
    W, H = 1280, 690
    m_bbox = (12.90, 11.33, 13.49, 12.04)
    d_bbox = (22.02, 32.45, 22.93, 32.94)
    m_pos = (68, 86, 480, 500)
    d_pos = (636, 148, 595, 376)

    # Maiduguri directly from exported S5_PCUFZ_30m.tif
    s_mrgb = GeoTiffSampler(OUT_DIR / "NGA_MAIDUGURI_2024_S6_post_S2_RGB_30m.tif")
    s_mpcu = GeoTiffSampler(OUT_DIR / "NGA_MAIDUGURI_2024_S5_PCUFZ_30m.tif")
    mr, mg, mb = s_mrgb.sample_grid_byte(m_bbox, m_pos[2], m_pos[3], [0, 1, 2])
    mpcu = s_mpcu.sample_grid_byte(m_bbox, m_pos[2], m_pos[3], [0])[0]
    s_mrgb.close()
    s_mpcu.close()

    m_out = bytearray(m_pos[2] * m_pos[3] * 3)
    for i in range(m_pos[2] * m_pos[3]):
        c = mpcu[i]
        if c in PCUFZ_COLORS:
            cr, cg, cb = PCUFZ_COLORS[c]
            w_c = 0.85 if c >= 3 else 0.72
            m_out[3 * i] = int(w_c * cr + (1 - w_c) * mr[i])
            m_out[3 * i + 1] = int(w_c * cg + (1 - w_c) * mg[i])
            m_out[3 * i + 2] = int(w_c * cb + (1 - w_c) * mb[i])
        else:
            m_out[3 * i : 3 * i + 3] = bytes((242, 245, 248))
    m_uri = encode_rgb_png_data_uri(m_out, m_pos[2], m_pos[3])

    # Derna PCUFZ reconstructed bit-for-bit from S2_CRFCI_30m (band 1) + S3_multisensor_30m (band 5)
    s_drgb = GeoTiffSampler(OUT_DIR / "LBY_DERNA_2023_S6_post_S2_RGB_30m.tif")
    s_dcr = GeoTiffSampler(OUT_DIR / "LBY_DERNA_2023_S2_CRFCI_30m.tif")
    s_ds3 = GeoTiffSampler(OUT_DIR / "LBY_DERNA_2023_S3_multisensor_30m.tif")
    dr, dg, db = s_drgb.sample_grid_byte(d_bbox, d_pos[2], d_pos[3], [0, 1, 2])
    dcr = s_dcr.sample_grid_float(d_bbox, d_pos[2], d_pos[3], 1)  # crfci_coupled
    dhyb = s_ds3.sample_grid_byte(d_bbox, d_pos[2], d_pos[3], [5])[0]  # cascade_hybrid_footprint
    s_drgb.close()
    s_dcr.close()
    s_ds3.close()

    d_out = bytearray(d_pos[2] * d_pos[3] * 3)
    for i in range(d_pos[2] * d_pos[3]):
        v = dcr[i]
        h = dhyb[i]
        if math.isnan(v) or (dr[i] == 0 and dg[i] == 0 and db[i] == 0):
            d_out[3 * i : 3 * i + 3] = bytes((242, 245, 248))
            continue
        # Exact Stage 5 PCUFZ classification rule
        c = 1
        if v >= 0.55 and h == 0:
            c = 2
        elif v < 0.35 and h == 1:
            c = 2
        elif 0.35 <= v < 0.65 and h == 1:
            c = 3
        elif v >= 0.65 and h == 1:
            c = 4
        cr, cg, cb = PCUFZ_COLORS[c]
        w_c = 0.88 if c >= 3 else 0.72
        d_out[3 * i] = int(w_c * cr + (1 - w_c) * dr[i])
        d_out[3 * i + 1] = int(w_c * cg + (1 - w_c) * dg[i])
        d_out[3 * i + 2] = int(w_c * cb + (1 - w_c) * db[i])
    d_uri = encode_rgb_png_data_uri(d_out, d_pos[2], d_pos[3])

    m_basins = load_hybas_polygons("NGA_MAIDUGURI_2024_S2_basin_susceptibility.csv")
    d_basins = load_hybas_polygons("LBY_DERNA_2023_S2_basin_susceptibility.csv")

    p: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<style>",
        "  text { font-family: 'DejaVu Sans', Arial, sans-serif; fill: #1a1a1a; }",
        "  .title { font-size: 16px; font-weight: 700; }",
        "  .ptitle { font-size: 12.5px; font-weight: 700; }",
        "  .tick { font-size: 9px; fill: #333; }",
        "  .legend { font-size: 10px; fill: #222; }",
        "  .maplbl-halo { font-size: 9.5px; font-weight: 700; fill: #ffffff; stroke: #ffffff; stroke-width: 3.2; stroke-linejoin: round; }",
        "  .maplbl { font-size: 9.5px; font-weight: 700; fill: #111111; }",
        "</style>",
        "<defs>",
        f'  <clipPath id="clipM5"><rect x="{m_pos[0]}" y="{m_pos[1]}" width="{m_pos[2]}" height="{m_pos[3]}"/></clipPath>',
        f'  <clipPath id="clipD5"><rect x="{d_pos[0]}" y="{d_pos[1]}" width="{d_pos[2]}" height="{d_pos[3]}"/></clipPath>',
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{W/2}" y="30" text-anchor="middle" class="title">'
        'Potential Cascading Urban Flood Hazard Zones (PCUFZ, 30 m) &amp; Priority HydroBASINS Hotspots</text>',
    ]

    # --- Panel (a): Maiduguri ---
    mx, my, mw_m, mh_m = m_pos
    p.append('<g clip-path="url(#clipM5)">')
    p.append(f'  <image x="{mx}" y="{my}" width="{mw_m}" height="{mh_m}" href="{m_uri}" preserveAspectRatio="none"/>')
    for hid, rings, (cx_b, cy_b) in m_basins:
        is_top = hid in ("1121927710", "1120740150")
        dpath = rings_to_svg_path(rings, m_bbox, mx, my, mw_m, mh_m)
        p.append(f'  <path d="{dpath}" fill="none" stroke="{"#000000" if is_top else "#333333"}" stroke-width="{"2.0" if is_top else "0.8"}" stroke-opacity="{"0.95" if is_top else "0.65"}"/>')
        if is_top:
            lx, ly = proj_pt(cx_b, cy_b, m_bbox, mx, my, mw_m, mh_m)
            tag = "#1 Core (193k pop)" if hid == "1121927710" else "#2 Downstream (46k)"
            p.append(f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" class="maplbl-halo">{tag}</text>')
            p.append(f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" class="maplbl">{tag}</text>')
    dx_a, dy_a = proj_pt(13.2791, 11.7229, m_bbox, mx, my, mw_m, mh_m)
    add_dam_marker(p, dx_a, dy_a, "Alau Dam", dx=9, dy=-4)
    p.append("</g>")
    add_cartographic_frame(p, "clipM5", mx, my, mw_m, mh_m, m_bbox, "(a) Maiduguri PCUFZ (274.1k Exposed Residents; 46.6k Buildings)", 10, 0.15, 0.15)

    # --- Panel (b): Derna ---
    dx, dy, mw_d, mh_d = d_pos
    p.append('<g clip-path="url(#clipD5)">')
    p.append(f'  <image x="{dx}" y="{dy}" width="{mw_d}" height="{mh_d}" href="{d_uri}" preserveAspectRatio="none"/>')
    for hid, rings, (cx_b, cy_b) in d_basins:
        is_top = hid in ("1120033270", "1120033260", "1120033280")
        dpath = rings_to_svg_path(rings, d_bbox, dx, dy, mw_d, mh_d)
        p.append(f'  <path d="{dpath}" fill="none" stroke="{"#000000" if is_top else "#333333"}" stroke-width="{"1.7" if is_top else "0.8"}" stroke-opacity="{"0.9" if is_top else "0.65"}"/>')
    d1x, d1y = proj_pt(22.5771, 32.6594, d_bbox, dx, dy, mw_d, mh_d)
    d2x, d2y = proj_pt(22.6314, 32.7531, d_bbox, dx, dy, mw_d, mh_d)
    add_dam_marker(p, d1x, d1y, "Abu Mansour", dx=-10, dy=15, anchor="end")
    add_dam_marker(p, d2x, d2y, "Al-Bilad / Derna", dx=10, dy=-5)
    # Note interior arid plateau wetting
    px_n, py_n = proj_pt(22.28, 32.55, d_bbox, dx, dy, mw_d, mh_d)
    p.append(f'  <text x="{px_n:.1f}" y="{py_n:.1f}" text-anchor="middle" class="maplbl-halo">Arid plateau SAR wetting</text>')
    p.append(f'  <text x="{px_n:.1f}" y="{py_n:.1f}" text-anchor="middle" class="maplbl">Arid plateau SAR wetting</text>')
    p.append(f'  <text x="{px_n:.1f}" y="{py_n+12:.1f}" text-anchor="middle" class="maplbl-halo">(non-dam corridor; fDam = 0)</text>')
    p.append(f'  <text x="{px_n:.1f}" y="{py_n+12:.1f}" text-anchor="middle" class="maplbl">(non-dam corridor; fDam = 0)</text>')
    p.append("</g>")
    add_cartographic_frame(p, "clipD5", dx, dy, mw_d, mh_d, d_bbox, "(b) Wadi Derna PCUFZ (Hotspots Focused Along Dam Corridor)", 15, 0.20, 0.15)

    # Bottom legend
    ly = 626
    p.append(f'<rect x="70" y="{ly-14}" width="1140" height="52" rx="4" fill="#f8f9fa" stroke="#d0d7de"/>')
    leg_items = [
        ("#3288bd", "Class 1: Low Potential Hazard", 90),
        ("#fee08b", "Class 2: Moderate Potential Hazard", 310),
        ("#f46d43", "Class 3: High Potential Hazard", 560),
        ("#a50026", "Class 4: Very High Cascading Hotspot", 790),
    ]
    for col, txt, ix in leg_items:
        p.append(f'<rect x="{ix}" y="{ly-3}" width="14" height="12" rx="1.5" fill="{col}" stroke="#444" stroke-width="0.5"/>')
        p.append(f'<text x="{ix+20}" y="{ly+7}" class="legend" font-weight="600">{txt}</text>')
    p.append(
        f'<text x="{W/2}" y="{ly+28}" text-anchor="middle" class="tick">'
        'Non-causal framing: PCUFZ indicates spatial co-location of watershed conditioning (CRFCI) and satellite-detected cascade footprints. Bold outlines denote priority HydroBASINS L12 sub-basins.</text>'
    )
    p.append("</svg>")
    save_svg_and_png("\n".join(p), "fig5_pcufz_hazard_and_hotspots", W, H, scale=2.0)


def main() -> int:
    print("Rendering framed 300-DPI cartographic spatial maps from exported BigTIFFs...")
    build_fig1_susceptibility()
    build_fig4_multisensor_zoom()
    build_fig5_pcufz()
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
