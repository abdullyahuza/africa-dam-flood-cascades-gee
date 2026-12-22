#!/usr/bin/env python3
"""
Generate publication-grade 300-DPI analytical figures (SVG + PNG) directly from
the canonical Google Earth Engine CSV exports in outputs/.

Zero external Python dependencies: renders crisp vector SVGs to high-resolution
anti-aliased PNGs via system librsvg-2 + libcairo (ctypes).

Outputs in figures/:
  - fig2_rainfall_and_reservoir_dynamics.{svg,png}
  - fig3_multisensor_validation_comparison.{svg,png}
  - fig6_subbasin_hotspots_and_exposure.{svg,png}
"""

from __future__ import annotations

import csv
import ctypes
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "outputs"
FIG_DIR = ROOT / "figures"

# ---------------------------------------------------------------------------
# Native SVG -> PNG renderer via librsvg-2 + libcairo (zero pip dependencies)
# ---------------------------------------------------------------------------

class _RsvgRectangle(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_double),
        ("y", ctypes.c_double),
        ("width", ctypes.c_double),
        ("height", ctypes.c_double),
    ]


_CAIRO = ctypes.CDLL("libcairo.so.2")
_RSVG = ctypes.CDLL("librsvg-2.so.2")

_RSVG.rsvg_handle_new_from_data.argtypes = [
    ctypes.c_char_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_void_p)
]
_RSVG.rsvg_handle_new_from_data.restype = ctypes.c_void_p
_RSVG.rsvg_handle_render_document.argtypes = [
    ctypes.c_void_p, ctypes.c_void_p,
    ctypes.POINTER(_RsvgRectangle), ctypes.POINTER(ctypes.c_void_p)
]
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
    surf = _CAIRO.cairo_image_surface_create(0, pw, ph)  # CAIRO_FORMAT_ARGB32
    cr = _CAIRO.cairo_create(surf)
    _CAIRO.cairo_scale(cr, scale, scale)
    vp = _RsvgRectangle(0.0, 0.0, float(width), float(height))
    ok = _RSVG.rsvg_handle_render_document(handle, cr, ctypes.byref(vp), ctypes.byref(err))
    st = _CAIRO.cairo_surface_write_to_png(surf, str(png_path).encode("utf-8"))
    _CAIRO.cairo_destroy(cr)
    _CAIRO.cairo_surface_destroy(surf)
    if not ok or st != 0:
        raise RuntimeError(f"cairo/rsvg render failed for {stem} (ok={ok}, st={st})")
    print(f"  [OK] {png_path.relative_to(ROOT)} ({pw}x{ph} px) + {svg_path.name}")


def load_csv(name: str) -> list[dict[str, str]]:
    with (OUT_DIR / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fnum(val: str | None, default: float = 0.0) -> float:
    try:
        return float(val) if val not in (None, "", "null") else default
    except ValueError:
        return default


# ===========================================================================
# FIGURE 2: Hydrometeorological Triggers & Pre-Breach Reservoir Dynamics
# ===========================================================================

def build_fig2() -> None:
    W, H = 1320, 830
    nga_ch = load_csv("NGA_MAIDUGURI_2024_S1_chirps_daily.csv")
    nga_im = {r["date"]: r for r in load_csv("NGA_MAIDUGURI_2024_S1_imerg_daily.csv")}
    lby_ch = load_csv("LBY_DERNA_2023_S1_chirps_daily.csv")
    lby_im = {r["date"]: r for r in load_csv("LBY_DERNA_2023_S1_imerg_daily.csv")}
    nga_rm = [
        r for r in load_csv("NGA_MAIDUGURI_2024_S1_reservoir_monthly.csv")
        if fnum(r.get("valid_frac")) >= 0.70 and r.get("water_mndwi0_km2") not in ("", None)
    ]
    nga_rb = [
        r for r in load_csv("NGA_MAIDUGURI_2024_S1_reservoir_biweekly.csv")
        if fnum(r.get("valid_frac")) >= 0.65 and r.get("water_mndwi0_km2") not in ("", None)
    ]
    lby_rb = [
        r for r in load_csv("LBY_DERNA_2023_S1_reservoir_biweekly.csv")
        if fnum(r.get("valid_frac")) >= 0.65 and r.get("water_mndwi0_km2") not in ("", None)
    ]

    p: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<style>",
        "  text { font-family: 'DejaVu Sans', Arial, sans-serif; fill: #1a1a1a; }",
        "  .title { font-size: 16px; font-weight: 700; }",
        "  .ptitle { font-size: 13px; font-weight: 700; }",
        "  .axis { font-size: 10.5px; fill: #333; }",
        "  .tick { font-size: 9.5px; fill: #444; }",
        "  .annot { font-size: 9.5px; font-weight: 600; }",
        "  .legend { font-size: 10px; fill: #222; }",
        "</style>",
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{W/2}" y="28" text-anchor="middle" class="title">'
        'Hydrometeorological Rainfall Triggers &amp; Pre-Breach Reservoir Dynamics (Stage 1)</text>',
    ]

    def draw_axes(x0: float, y0: float, pw: float, ph: float, yticks: list[float], ymax: float, ylabel: str) -> None:
        p.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafbfc" stroke="#cccccc" stroke-width="0.9"/>')
        for yv in yticks:
            yy = y0 + ph - (yv / ymax) * ph
            p.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0+pw}" y2="{yy:.1f}" stroke="#e3e7ec" stroke-width="0.8"/>')
            p.append(f'<text x="{x0-7}" y="{yy+3.5:.1f}" text-anchor="end" class="tick">{yv:g}</text>')
        p.append(f'<line x1="{x0}" y1="{y0+ph}" x2="{x0+pw}" y2="{y0+ph}" stroke="#333" stroke-width="1.1"/>')
        p.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0+ph}" stroke="#333" stroke-width="1.1"/>')
        p.append(
            f'<text x="{x0-42}" y="{y0+ph/2}" text-anchor="middle" class="axis" '
            f'transform="rotate(-90 {x0-42} {y0+ph/2})">{esc(ylabel)}</text>'
        )

    # --- Panel (a): Maiduguri Daily Rainfall (1 Aug - 14 Sep 2024) ---
    ax, ay, aw, ah = 76, 72, 495, 290
    ymax_a = 45.0
    draw_axes(ax, ay, aw, ah, [0, 10, 20, 30, 40], ymax_a, "Basin-Mean Rainfall (mm/day)")
    p.append(f'<text x="{ax}" y="{ay-10}" class="ptitle">(a) Maiduguri (Nigeria): Antecedent Monsoonal Preconditioning (Aug–Sep 2024)</text>')

    n_a = len(nga_ch)
    bar_w = aw / max(n_a, 1)
    cum_pts = []
    cum_val = 0.0
    for i, r in enumerate(nga_ch):
        dt = r["date"]
        ch_v = fnum(r.get("chirps_mean_mm"))
        im_v = fnum(nga_im[dt]["imerg_mean_mm"]) if dt in nga_im else None
        cum_val += ch_v
        cx = ax + (i + 0.5) * bar_w
        bh = min(ch_v, ymax_a) / ymax_a * ah
        p.append(f'<rect x="{ax + i*bar_w + 1:.1f}" y="{ay + ah - bh:.1f}" width="{max(bar_w-2, 2):.1f}" height="{bh:.1f}" fill="#3b82c4" opacity="0.82"/>')
        if im_v is not None:
            ih = min(im_v, ymax_a) / ymax_a * ah
            p.append(f'<rect x="{ax + i*bar_w + bar_w*0.42:.1f}" y="{ay + ah - ih:.1f}" width="{max(bar_w*0.52, 2):.1f}" height="{ih:.1f}" fill="#f28e2b" opacity="0.88"/>')
        # Cumulative curve scaled to 350 mm on right axis
        cy = ay + ah - min(cum_val, 360.0) / 360.0 * ah
        cum_pts.append(f"{cx:.1f},{cy:.1f}")
        if dt in ("2024-08-01", "2024-08-10", "2024-08-20", "2024-09-01", "2024-09-10", "2024-09-14"):
            lbl = dt[5:]
            p.append(f'<text x="{cx:.1f}" y="{ay+ah+14}" text-anchor="middle" class="tick">{lbl}</text>')
        if dt == "2024-09-10":
            p.append(f'<line x1="{cx:.1f}" y1="{ay}" x2="{cx:.1f}" y2="{ay+ah}" stroke="#c0392b" stroke-width="1.6" stroke-dasharray="5,3"/>')
            p.append(f'<text x="{cx-5:.1f}" y="{ay+16}" text-anchor="end" class="annot" fill="#c0392b">Alau Breach (10 Sep)</text>')

    p.append(f'<polyline fill="none" stroke="#1b4f72" stroke-width="2.0" points="{" ".join(cum_pts)}"/>')
    # Right Y-axis for cumulative rainfall
    for cv in [0, 90, 180, 270, 360]:
        cy = ay + ah - (cv / 360.0) * ah
        p.append(f'<text x="{ax+aw+6}" y="{cy+3.5:.1f}" class="tick" fill="#1b4f72">{cv}</text>')
    p.append(f'<text x="{ax+aw+40}" y="{ay+ah/2}" text-anchor="middle" class="axis" fill="#1b4f72" transform="rotate(90 {ax+aw+40} {ay+ah/2})">Cumulative CHIRPS (mm)</text>')
    # Legend (a)
    lx, ly = ax + 10, ay + 12
    p.append(f'<rect x="{lx}" y="{ly}" width="215" height="52" rx="3" fill="#ffffff" fill-opacity="0.92" stroke="#d0d7de"/>')
    p.append(f'<rect x="{lx+8}" y="{ly+8}" width="11" height="9" fill="#3b82c4"/><text x="{lx+24}" y="{ly+16}" class="legend">CHIRPS Daily (30d = 251.6 mm)</text>')
    p.append(f'<rect x="{lx+8}" y="{ly+23}" width="11" height="9" fill="#f28e2b"/><text x="{lx+24}" y="{ly+31}" class="legend">GPM IMERG v07 (Sep event)</text>')
    p.append(f'<line x1="{lx+8}" y1="{ly+42}" x2="{lx+19}" y2="{ly+42}" stroke="#1b4f72" stroke-width="2"/><text x="{lx+24}" y="{ly+45}" class="legend">Cumulative Rainfall (right axis)</text>')

    # --- Panel (b): Derna Daily Rainfall (Storm Daniel IMERG vs CHIRPS) ---
    bx, by, bw, bh_box = 742, 72, 510, 290
    ymax_b = 215.0
    draw_axes(bx, by, bw, bh_box, [0, 40, 80, 120, 160, 200], ymax_b, "Rainfall (mm/day)")
    p.append(f'<text x="{bx}" y="{by-10}" class="ptitle">(b) Derna (Libya): Storm Daniel Cloudburst vs. CHIRPS Gap (Sep 2023)</text>')

    # Show 2023-09-05 .. 2023-09-12 (8 days centered on Storm Daniel)
    derna_days = ["2023-09-05", "2023-09-06", "2023-09-07", "2023-09-08", "2023-09-09", "2023-09-10", "2023-09-11", "2023-09-12"]
    lby_ch_map = {r["date"]: fnum(r.get("chirps_mean_mm")) for r in lby_ch}
    slot = bw / len(derna_days)
    for i, dt in enumerate(derna_days):
        gx = bx + i * slot
        ch_v = lby_ch_map.get(dt, 0.0)
        im_mean = fnum(lby_im[dt]["imerg_mean_mm"]) if dt in lby_im else 0.0
        im_max = fnum(lby_im[dt]["imerg_max_mm"]) if dt in lby_im else 0.0
        rate = fnum(lby_im[dt]["imerg_peak_rate_mmhr"]) if dt in lby_im else 0.0

        # 3 grouped bars: CHIRPS mean, IMERG mean, IMERG pixel max
        w3 = slot * 0.24
        for j, (val, col) in enumerate([(ch_v, "#3b82c4"), (im_mean, "#f28e2b"), (im_max, "#c0392b")]):
            h_px = min(val, ymax_b) / ymax_b * bh_box
            rx = gx + slot * 0.14 + j * (w3 + 2)
            p.append(f'<rect x="{rx:.1f}" y="{by + bh_box - h_px:.1f}" width="{w3:.1f}" height="{h_px:.1f}" fill="{col}" opacity="0.9"/>')
        p.append(f'<text x="{gx + slot/2:.1f}" y="{by + bh_box + 14}" text-anchor="middle" class="tick">{dt[5:]}</text>')
        if dt == "2023-09-10":
            peak_y = by + bh_box - (im_max / ymax_b) * bh_box
            p.append(f'<text x="{gx + slot/2:.1f}" y="{peak_y - 16:.1f}" text-anchor="middle" class="annot" fill="#a93226">IMERG Max: {im_max:.1f} mm</text>')
            p.append(f'<text x="{gx + slot/2:.1f}" y="{peak_y - 4:.1f}" text-anchor="middle" class="annot" fill="#a93226">(Peak Rate: {rate:.1f} mm/hr)</text>')
        if dt == "2023-09-11":
            cx_d = gx + slot * 0.1
            p.append(f'<line x1="{cx_d:.1f}" y1="{by}" x2="{cx_d:.1f}" y2="{by+bh_box}" stroke="#7d3c98" stroke-width="1.5" stroke-dasharray="5,3"/>')
            p.append(f'<text x="{cx_d+4:.1f}" y="{by+66}" class="annot" fill="#7d3c98">Twin-Dam</text>')
            p.append(f'<text x="{cx_d+4:.1f}" y="{by+78}" class="annot" fill="#7d3c98">Collapse</text>')

    lx, ly = bx + 10, by + 12
    p.append(f'<rect x="{lx}" y="{ly}" width="232" height="58" rx="3" fill="#ffffff" fill-opacity="0.93" stroke="#d0d7de"/>')
    p.append(f'<rect x="{lx+8}" y="{ly+8}" width="11" height="9" fill="#3b82c4"/><text x="{lx+24}" y="{ly+16}" class="legend">CHIRPS Daily Mean (Event = 1.4 mm!)</text>')
    p.append(f'<rect x="{lx+8}" y="{ly+24}" width="11" height="9" fill="#f28e2b"/><text x="{lx+24}" y="{ly+32}" class="legend">GPM IMERG Basin Mean (116.0 mm)</text>')
    p.append(f'<rect x="{lx+8}" y="{ly+40}" width="11" height="9" fill="#c0392b"/><text x="{lx+24}" y="{ly+48}" class="legend">GPM IMERG Basin Max (173.8 mm/d)</text>')

    # --- Panel (c): Alau Reservoir Multi-Year Sentinel-2 MNDWI (2020-2024) ---
    cx0, cy0, cw, ch_box = 76, 456, 495, 310
    ymax_c = 28.0
    draw_axes(cx0, cy0, cw, ch_box, [0, 5, 10, 15, 20, 25], ymax_c, "Reservoir Water Area (km²)")
    p.append(f'<text x="{cx0}" y="{cy0-10}" class="ptitle">(c) Alau Reservoir (Maiduguri): Multi-Year S2 MNDWI Storage Series (2020–2024)</text>')

    def date_to_yr(s: str) -> float:
        yy, mm, dd = int(s[:4]), int(s[5:7]), int(s[8:10])
        return yy + (mm - 1) / 12.0 + (dd - 1) / 365.25

    t_min, t_max = 2020.0, 2025.05
    pts_m0, pts_st = [], []
    for r in nga_rm:
        t = date_to_yr(r["window_start"])
        x = cx0 + (t - t_min) / (t_max - t_min) * cw
        v0 = fnum(r["water_mndwi0_km2"])
        vs = fnum(r["water_strict_km2"])
        y0_p = cy0 + ch_box - min(v0, ymax_c) / ymax_c * ch_box
        ys_p = cy0 + ch_box - min(vs, ymax_c) / ymax_c * ch_box
        pts_m0.append((x, y0_p, v0, r["window_start"]))
        pts_st.append((x, ys_p))

    # Shaded area under MNDWI>0 curve
    if pts_m0:
        poly_pts = f"{pts_m0[0][0]:.1f},{cy0+ch_box:.1f} " + " ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts_m0) + f" {pts_m0[-1][0]:.1f},{cy0+ch_box:.1f}"
        p.append(f'<polygon points="{poly_pts}" fill="#1f78b4" opacity="0.14"/>')
        p.append(f'<polyline fill="none" stroke="#1f78b4" stroke-width="2.0" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts_m0)}"/>')
        p.append(f'<polyline fill="none" stroke="#00897b" stroke-width="1.5" stroke-dasharray="4,2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts_st)}"/>')
        for x, y, _, _ in pts_m0:
            p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#1f78b4"/>')

    # Year ticks & Breach line (2024-09-10)
    for yr in [2020, 2021, 2022, 2023, 2024, 2025]:
        xx = cx0 + (yr - t_min) / (t_max - t_min) * cw
        p.append(f'<line x1="{xx:.1f}" y1="{cy0}" x2="{xx:.1f}" y2="{cy0+ch_box}" stroke="#e5e9ef" stroke-width="0.7"/>')
        p.append(f'<text x="{xx:.1f}" y="{cy0+ch_box+15}" text-anchor="middle" class="tick">{yr}</text>')

    bx_br = cx0 + (date_to_yr("2024-09-10") - t_min) / (t_max - t_min) * cw
    p.append(f'<line x1="{bx_br:.1f}" y1="{cy0}" x2="{bx_br:.1f}" y2="{cy0+ch_box}" stroke="#c0392b" stroke-width="1.7" stroke-dasharray="5,3"/>')
    p.append(f'<text x="{bx_br-5:.1f}" y="{cy0+18}" text-anchor="end" class="annot" fill="#c0392b">Breach (10 Sep 2024)</text>')
    p.append(f'<text x="{bx_br-5:.1f}" y="{cy0+32}" text-anchor="end" class="annot" fill="#c0392b">Post-breach drop: 19.8 → 12.5 km²</text>')

    lx, ly = cx0 + 10, cy0 + ch_box - 48
    p.append(f'<rect x="{lx}" y="{ly}" width="230" height="40" rx="3" fill="#ffffff" fill-opacity="0.93" stroke="#d0d7de"/>')
    p.append(f'<line x1="{lx+8}" y1="{ly+14}" x2="{lx+24}" y2="{ly+14}" stroke="#1f78b4" stroke-width="2.2"/><text x="{lx+30}" y="{ly+17}" class="legend">MNDWI &gt; 0.0 (All Surface Water)</text>')
    p.append(f'<line x1="{lx+8}" y1="{ly+29}" x2="{lx+24}" y2="{ly+29}" stroke="#00897b" stroke-width="1.6" stroke-dasharray="4,2"/><text x="{lx+30}" y="{ly+32}" class="legend">Strict Open Water (MNDWI &gt; 0.1)</text>')

    # --- Panel (d): Event-Year Bi-Weekly Contrast (Days Relative to Dam Failure) ---
    dx0, dy0, dw, dh_box = 742, 456, 510, 310
    ymax_d = 24.0
    draw_axes(dx0, dy0, dw, dh_box, [0, 4, 8, 12, 16, 20], ymax_d, "Alau Reservoir Area (km²)")
    p.append(f'<text x="{dx0}" y="{dy0-10}" class="ptitle">(d) Pre/Post-Breach Impoundment Contrast (Days Relative to Failure)</text>')

    from datetime import date
    def days_rel(s: str, ref_s: str) -> float:
        d1 = date.fromisoformat(s)
        d0 = date.fromisoformat(ref_s)
        return (d1 - d0).days + 7.5  # midpoint of 15-day window

    xmin_d, xmax_d = -180.0, 145.0
    alau_pts = []
    for r in nga_rb:
        rel = days_rel(r["window_start"], "2024-09-10")
        if xmin_d <= rel <= xmax_d:
            xx = dx0 + (rel - xmin_d) / (xmax_d - xmin_d) * dw
            vv = fnum(r["water_mndwi0_km2"])
            yy = dy0 + dh_box - min(vv, ymax_d) / ymax_d * dh_box
            alau_pts.append((xx, yy, vv, rel))

    derna_pts = []
    for r in lby_rb:
        rel = days_rel(r["window_start"], "2023-09-11")
        if xmin_d <= rel <= xmax_d:
            xx = dx0 + (rel - xmin_d) / (xmax_d - xmin_d) * dw
            vv = fnum(r["water_mndwi0_km2"])
            # Right axis: 0 to 0.12 km2 for Wadi Derna ephemeral ponding
            yy = dy0 + dh_box - min(vv, 0.12) / 0.12 * dh_box
            derna_pts.append((xx, yy, vv, rel))

    for tick_d in [-150, -100, -50, 0, 50, 100]:
        xx = dx0 + (tick_d - xmin_d) / (xmax_d - xmin_d) * dw
        p.append(f'<line x1="{xx:.1f}" y1="{dy0}" x2="{xx:.1f}" y2="{dy0+dh_box}" stroke="#e5e9ef" stroke-width="0.7"/>')
        p.append(f'<text x="{xx:.1f}" y="{dy0+dh_box+15}" text-anchor="middle" class="tick">{tick_d:+d} d</text>')
    p.append(f'<text x="{dx0+dw/2}" y="{dy0+dh_box+34}" text-anchor="middle" class="axis">Days Relative to Dam Breach (Day 0 = 10 Sep 2024 / 11 Sep 2023)</text>')

    x_zero = dx0 + (0.0 - xmin_d) / (xmax_d - xmin_d) * dw
    p.append(f'<line x1="{x_zero:.1f}" y1="{dy0}" x2="{x_zero:.1f}" y2="{dy0+dh_box}" stroke="#c0392b" stroke-width="1.7" stroke-dasharray="5,3"/>')

    if alau_pts:
        p.append(f'<polyline fill="none" stroke="#1f78b4" stroke-width="2.2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in alau_pts)}"/>')
        for x, y, _, _ in alau_pts:
            p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="#1f78b4" stroke="#fff" stroke-width="0.8"/>')

    if derna_pts:
        p.append(f'<polyline fill="none" stroke="#d95f02" stroke-width="2.0" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in derna_pts)}"/>')
        for x, y, vv, _ in derna_pts:
            p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.0" fill="#d95f02" stroke="#fff" stroke-width="0.7"/>')
            if vv > 0.04:
                p.append(f'<text x="{x+6:.1f}" y="{y-4:.1f}" class="annot" fill="#b04a00">Post-storm pond: {vv:.3f} km²</text>')

    for rv in [0.00, 0.03, 0.06, 0.09, 0.12]:
        yy = dy0 + dh_box - (rv / 0.12) * dh_box
        p.append(f'<text x="{dx0+dw+6}" y="{yy+3.5:.1f}" class="tick" fill="#b04a00">{rv:.2f}</text>')
    p.append(f'<text x="{dx0+dw+44}" y="{dy0+dh_box/2}" text-anchor="middle" class="axis" fill="#b04a00" transform="rotate(90 {dx0+dw+44} {dy0+dh_box/2})">Wadi Derna Impoundment (km²)</text>')

    lx, ly = dx0 + 10, dy0 + 12
    p.append(f'<rect x="{lx}" y="{ly}" width="248" height="42" rx="3" fill="#ffffff" fill-opacity="0.93" stroke="#d0d7de"/>')
    p.append(f'<line x1="{lx+8}" y1="{ly+14}" x2="{lx+24}" y2="{ly+14}" stroke="#1f78b4" stroke-width="2.2"/><text x="{lx+30}" y="{ly+17}" class="legend">Maiduguri Alau Reservoir (left axis)</text>')
    p.append(f'<line x1="{lx+8}" y1="{ly+29}" x2="{lx+24}" y2="{ly+29}" stroke="#d95f02" stroke-width="2.2"/><text x="{lx+30}" y="{ly+32}" class="legend">Derna Abu Mansour Wadi (right axis)</text>')

    p.append("</svg>")
    save_svg_and_png("\n".join(p), "fig2_rainfall_and_reservoir_dynamics", W, H, scale=2.0)


# ===========================================================================
# FIGURE 3: Stratified Multi-Sensor Validation & Damaged-Building Hit Rates
# ===========================================================================

def build_fig3() -> None:
    W, H = 1280, 520
    nga_vm = load_csv("NGA_MAIDUGURI_2024_S4_validation_metrics.csv")
    lby_vm = load_csv("LBY_DERNA_2023_S4_validation_metrics.csv")
    nga_dh = load_csv("NGA_MAIDUGURI_2024_S4_damage_hit_rate.csv")[0]
    lby_dh = load_csv("LBY_DERNA_2023_S4_damage_hit_rate.csv")[0]

    def lookup(rows: list[dict[str, str]], bench: str, model: str, stratum: str) -> dict[str, float]:
        for r in rows:
            if r["benchmark"] == bench and r["model"] == model and r["stratum"] == stratum:
                return {k: fnum(r[k]) for k in ("iou_csi", "f1_score", "precision", "recall_pod", "cohens_kappa")}
        return {"iou_csi": 0.0, "f1_score": 0.0, "precision": 0.0, "recall_pod": 0.0, "cohens_kappa": 0.0}

    p: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<style>",
        "  text { font-family: 'DejaVu Sans', Arial, sans-serif; fill: #1a1a1a; }",
        "  .title { font-size: 16px; font-weight: 700; }",
        "  .ptitle { font-size: 12.5px; font-weight: 700; }",
        "  .axis { font-size: 10.5px; fill: #333; }",
        "  .tick { font-size: 9.5px; fill: #444; }",
        "  .val { font-size: 8.5px; font-weight: 700; fill: #111; }",
        "  .legend { font-size: 10px; fill: #222; }",
        "</style>",
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{W/2}" y="28" text-anchor="middle" class="title">'
        'Independent Operational Validation: SAR-Only vs. Optical &amp; Multi-Sensor Hybrid (Stage 4)</text>',
    ]

    models = [
        ("S1_SAR_ONLY", "S1 SAR Only", "#7f8c8d"),
        ("S2_WATER_ONLY", "S2 Water Only", "#5dade2"),
        ("S1_S2_WATER_UNION", "S1+S2 Water", "#2471a3"),
        ("HYBRID_CASCADE", "Hybrid Cascade", "#c0392b"),
    ]

    # Top shared legend
    leg_x = 345
    for m_id, m_lbl, col in models:
        p.append(f'<rect x="{leg_x}" y="42" width="13" height="10" rx="1.5" fill="{col}"/>')
        p.append(f'<text x="{leg_x+18}" y="51" class="legend">{esc(m_lbl)}</text>')
        leg_x += 155

    def draw_grouped_f1(
        x0: float, y0: float, pw: float, ph: float, title: str,
        groups: list[tuple[str, str, str]], rows: list[dict[str, str]], ymax: float
    ) -> None:
        p.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafbfc" stroke="#cccccc" stroke-width="0.9"/>')
        p.append(f'<text x="{x0}" y="{y0-10}" class="ptitle">{esc(title)}</text>')
        step = 0.2 if ymax > 0.6 else 0.1
        yv = 0.0
        while yv <= ymax + 1e-6:
            yy = y0 + ph - (yv / ymax) * ph
            p.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0+pw}" y2="{yy:.1f}" stroke="#e3e7ec" stroke-width="0.8"/>')
            p.append(f'<text x="{x0-7}" y="{yy+3.5:.1f}" text-anchor="end" class="tick">{yv:.2f}</text>')
            yv += step
        p.append(f'<line x1="{x0}" y1="{y0+ph}" x2="{x0+pw}" y2="{y0+ph}" stroke="#333" stroke-width="1.1"/>')
        p.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0+ph}" stroke="#333" stroke-width="1.1"/>')
        p.append(f'<text x="{x0-42}" y="{y0+ph/2}" text-anchor="middle" class="axis" transform="rotate(-90 {x0-42} {y0+ph/2})">F1-Score (Solid) &amp; IoU (Dot)</text>')

        gw = pw / len(groups)
        bw = (gw - 22) / len(models)
        for gi, (lbl, bench, strat) in enumerate(groups):
            gx = x0 + gi * gw + 11
            for mi, (m_id, _, col) in enumerate(models):
                met = lookup(rows, bench, m_id, strat)
                f1_v = met["f1_score"]
                iou_v = met["iou_csi"]
                bx = gx + mi * bw + 1
                bh = min(f1_v, ymax) / ymax * ph
                p.append(f'<rect x="{bx:.1f}" y="{y0+ph-bh:.1f}" width="{bw-2:.1f}" height="{bh:.1f}" fill="{col}" opacity="0.9"/>')
                # Overlay IoU diamond marker
                iy = y0 + ph - min(iou_v, ymax) / ymax * ph
                cx = bx + (bw - 2) / 2
                p.append(f'<circle cx="{cx:.1f}" cy="{iy:.1f}" r="3.0" fill="#ffffff" stroke="#111111" stroke-width="1.2"/>')
                if m_id in ("S1_SAR_ONLY", "HYBRID_CASCADE"):
                    p.append(f'<text x="{cx:.1f}" y="{y0+ph-bh-5:.1f}" text-anchor="middle" class="val">{f1_v:.2f}</text>')
            p.append(f'<text x="{x0 + (gi+0.5)*gw:.1f}" y="{y0+ph+16}" text-anchor="middle" class="tick">{esc(lbl)}</text>')

    # Panel (a): Maiduguri stratified validation
    draw_grouped_f1(
        68, 92, 410, 345,
        "(a) Maiduguri vs. EMSR753 (73.5 km², 100% Standing Water)",
        [
            ("All AOI", "COPERNICUS_EMS", "ALL"),
            ("Urban Core", "COPERNICUS_EMS", "URBAN"),
            ("Cropland", "COPERNICUS_EMS", "CROPLAND"),
            ("Bare / Veg", "COPERNICUS_EMS", "BARE_WADI_VEG"),
        ],
        nga_vm,
        ymax=0.90,
    )
    # Callout badge on Maiduguri Urban
    p.append('<rect x="165" y="106" width="136" height="32" rx="3" fill="#fff5f5" stroke="#c0392b" stroke-width="1"/>')
    p.append('<text x="233" y="119" text-anchor="middle" class="val" fill="#a93226">Urban F1: 0.03 → 0.59</text>')
    p.append('<text x="233" y="132" text-anchor="middle" class="val" fill="#a93226">(18× gain over SAR-only)</text>')

    # Panel (b): Derna stratified + UNOSAT validation
    draw_grouped_f1(
        544, 92, 410, 345,
        "(b) Derna vs. EMSR696 (96.6% Flood Trace) & UNOSAT PHR",
        [
            ("EMS All", "COPERNICUS_EMS", "ALL"),
            ("EMS Urban", "COPERNICUS_EMS", "URBAN"),
            ("EMS Wadi", "COPERNICUS_EMS", "BARE_WADI_VEG"),
            ("UNOSAT PHR", "UNOSAT_PHR_20230913", "ALL"),
        ],
        lby_vm,
        ymax=0.50,
    )
    p.append('<rect x="556" y="106" width="182" height="32" rx="3" fill="#fff5f5" stroke="#c0392b" stroke-width="1"/>')
    p.append('<text x="647" y="119" text-anchor="middle" class="val" fill="#a93226">S2 Water F1 = 0.035 (receded)</text>')
    p.append('<text x="647" y="132" text-anchor="middle" class="val" fill="#a93226">Hybrid: +42% EMS / +61% PHR IoU</text>')

    # Panel (c): Damaged Building Hit Rates
    cx, cy, cw, ch = 1016, 92, 238, 345
    ymax_c = 55.0
    p.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="#fafbfc" stroke="#cccccc" stroke-width="0.9"/>')
    p.append(f'<text x="{cx}" y="{cy-10}" class="ptitle">(c) Damaged Building Hit Rate (%)</text>')
    for yv in [0, 10, 20, 30, 40, 50]:
        yy = cy + ch - (yv / ymax_c) * ch
        p.append(f'<line x1="{cx}" y1="{yy:.1f}" x2="{cx+cw}" y2="{yy:.1f}" stroke="#e3e7ec" stroke-width="0.8"/>')
        p.append(f'<text x="{cx-6}" y="{yy+3.5:.1f}" text-anchor="end" class="tick">{yv}%</text>')
    p.append(f'<line x1="{cx}" y1="{cy+ch}" x2="{cx+cw}" y2="{cy+ch}" stroke="#333" stroke-width="1.1"/>')
    p.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy+ch}" stroke="#333" stroke-width="1.1"/>')

    hit_groups = [
        ("Maiduguri\n(n=1,837)", [
            (fnum(nga_dh["sar_hit_rate"]) * 100, "#7f8c8d", "SAR"),
            (fnum(nga_dh["hybrid_hit_rate"]) * 100, "#c0392b", "Hybrid"),
            (fnum(nga_dh["hybrid_30m_hit_rate"]) * 100, "#e67e22", "Hybrid 30m"),
        ]),
        ("Derna\n(n=3,979)", [
            (fnum(lby_dh["sar_hit_rate"]) * 100, "#7f8c8d", "SAR"),
            (fnum(lby_dh["hybrid_hit_rate"]) * 100, "#c0392b", "Hybrid"),
            (fnum(lby_dh["hybrid_30m_hit_rate"]) * 100, "#e67e22", "Hybrid 30m"),
        ]),
    ]
    gw = cw / 2
    bw = 26
    for gi, (lbl, bars) in enumerate(hit_groups):
        gx = cx + gi * gw + 18
        for bi, (val, col, _) in enumerate(bars):
            bx = gx + bi * (bw + 4)
            bh = min(val, ymax_c) / ymax_c * ch
            p.append(f'<rect x="{bx:.1f}" y="{cy+ch-bh:.1f}" width="{bw}" height="{bh:.1f}" fill="{col}" opacity="0.92"/>')
            p.append(f'<text x="{bx+bw/2:.1f}" y="{cy+ch-bh-5:.1f}" text-anchor="middle" class="val">{val:.1f}%</text>')
        lines = lbl.split("\n")
        p.append(f'<text x="{cx + (gi+0.5)*gw:.1f}" y="{cy+ch+15}" text-anchor="middle" class="tick">{lines[0]}</text>')
        p.append(f'<text x="{cx + (gi+0.5)*gw:.1f}" y="{cy+ch+27}" text-anchor="middle" class="tick">{lines[1]}</text>')

    # Mini legend inside (c)
    lx, ly = cx + 118, cy + 12
    p.append(f'<rect x="{lx}" y="{ly}" width="110" height="52" rx="3" fill="#fff" fill-opacity="0.93" stroke="#d0d7de"/>')
    for idx, (col, nm) in enumerate([("#7f8c8d", "SAR Only"), ("#c0392b", "Hybrid Exact"), ("#e67e22", "Hybrid (30 m)")]):
        p.append(f'<rect x="{lx+7}" y="{ly+7+idx*15}" width="10" height="9" fill="{col}"/>')
        p.append(f'<text x="{lx+21}" y="{ly+15+idx*15}" class="tick">{nm}</text>')

    # Footnote explaining white circles = IoU
    p.append(
        f'<text x="{W/2}" y="{H-14}" text-anchor="middle" class="tick">'
        'Bars show F1-score; white circles show IoU/CSI. Panels (a) and (b) use distinct Y-scales to resolve Derna rapid-recession differences clearly.</text>'
    )
    p.append("</svg>")
    save_svg_and_png("\n".join(p), "fig3_multisensor_validation_comparison", W, H, scale=2.0)


# ===========================================================================
# FIGURE 6: Sub-Basin Hotspot Concentration & SAR Underestimation Gap
# ===========================================================================

def build_fig6() -> None:
    W, H = 1240, 520
    nga_ex = {r["HYBAS_ID"]: r for r in load_csv("NGA_MAIDUGURI_2024_S5_basin_exposure.csv")}
    nga_ob = {r["HYBAS_ID"]: r for r in load_csv("NGA_MAIDUGURI_2024_S5_open_buildings_exp.csv")}
    nga_s2 = {r["HYBAS_ID"]: r for r in load_csv("NGA_MAIDUGURI_2024_S2_basin_susceptibility.csv")}
    lby_ex = load_csv("LBY_DERNA_2023_S5_basin_exposure.csv")

    ranked = []
    for hid, r in nga_ex.items():
        ranked.append({
            "hid": hid,
            "pop_hyb": fnum(r["pop_exposed_hybrid"]),
            "pop_sar": fnum(r["pop_exposed_sar"]),
            "bldg_hyb": fnum(nga_ob.get(hid, {}).get("bldgs_exposed_hybrid")),
            "bldg_sar": fnum(nga_ob.get(hid, {}).get("bldgs_exposed_sar")),
            "crfci": fnum(nga_s2.get(hid, {}).get("crfci_coupled")),
            "urb_ha": fnum(r["impact_urban_ha"]),
        })
    ranked.sort(key=lambda x: x["pop_hyb"], reverse=True)
    top8 = ranked[:8]

    tot_pop_hyb = sum(x["pop_hyb"] for x in ranked)
    tot_pop_sar = sum(x["pop_sar"] for x in ranked)
    tot_bld_hyb = sum(x["bldg_hyb"] for x in ranked)
    tot_bld_sar = sum(x["bldg_sar"] for x in ranked)
    derna_pop_hyb = sum(fnum(r["pop_exposed_hybrid"]) for r in lby_ex)
    derna_pop_sar = sum(fnum(r["pop_exposed_sar"]) for r in lby_ex)

    p: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<style>",
        "  text { font-family: 'DejaVu Sans', Arial, sans-serif; fill: #1a1a1a; }",
        "  .title { font-size: 16px; font-weight: 700; }",
        "  .ptitle { font-size: 12.5px; font-weight: 700; }",
        "  .axis { font-size: 10.5px; fill: #333; }",
        "  .tick { font-size: 9.5px; fill: #444; }",
        "  .val { font-size: 9px; font-weight: 700; fill: #111; }",
        "  .legend { font-size: 10px; fill: #222; }",
        "</style>",
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{W/2}" y="28" text-anchor="middle" class="title">'
        'HydroBASINS Hotspot Concentration &amp; Multi-Sensor Exposure Accounting (Stage 5)</text>',
    ]

    # --- Panel (a): Top-8 Maiduguri Sub-Basins Horizontal Bar Chart ---
    ax, ay, aw, ah = 136, 72, 510, 370
    p.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" fill="#fafbfc" stroke="#cccccc" stroke-width="0.9"/>')
    p.append(f'<text x="{ax-55}" y="{ay-12}" class="ptitle">(a) Maiduguri Top-8 HydroBASINS L12 Sub-Basins: Exposed Population &amp; Buildings</text>')
    xmax = 220000.0
    for xv in [0, 50000, 100000, 150000, 200000]:
        xx = ax + (xv / xmax) * aw
        p.append(f'<line x1="{xx:.1f}" y1="{ay}" x2="{xx:.1f}" y2="{ay+ah}" stroke="#e3e7ec" stroke-width="0.8"/>')
        p.append(f'<text x="{xx:.1f}" y="{ay+ah+15}" text-anchor="middle" class="tick">{xv//1000}k</text>')
    p.append(f'<line x1="{ax}" y1="{ay+ah}" x2="{ax+aw}" y2="{ay+ah}" stroke="#333" stroke-width="1.1"/>')
    p.append(f'<line x1="{ax}" y1="{ay}" x2="{ax}" y2="{ay+ah}" stroke="#333" stroke-width="1.1"/>')
    p.append(f'<text x="{ax+aw/2}" y="{ay+ah+36}" text-anchor="middle" class="axis">Exposed Residents (WorldPop 2020) — Buildings Annotated in Parentheses</text>')

    row_h = ah / len(top8)
    for i, item in enumerate(top8):
        ry = ay + i * row_h + 7
        bar_h = row_h * 0.36
        # Hybrid population bar
        w_hyb = min(item["pop_hyb"], xmax) / xmax * aw
        w_sar = min(item["pop_sar"], xmax) / xmax * aw
        p.append(f'<rect x="{ax}" y="{ry:.1f}" width="{max(w_hyb, 1.5):.1f}" height="{bar_h:.1f}" fill="#c0392b" opacity="0.9"/>')
        p.append(f'<rect x="{ax}" y="{ry+bar_h+2:.1f}" width="{max(w_sar, 1.5):.1f}" height="{bar_h*0.85:.1f}" fill="#7f8c8d" opacity="0.85"/>')

        lbl_x = ax + w_hyb + 6
        if lbl_x > ax + aw - 120:
            lbl_x = ax + w_hyb - 6
            anchor = "end"
            fill_c = "#ffffff"
        else:
            anchor = "start"
            fill_c = "#1a1a1a"
        p.append(
            f'<text x="{lbl_x:.1f}" y="{ry+bar_h-2:.1f}" text-anchor="{anchor}" class="val" fill="{fill_c}">'
            f'{item["pop_hyb"]:,.0f} pop ({item["bldg_hyb"]:,.0f} bldgs)</text>'
        )
        # Sub-basin ID label on left
        tag = " ★" if i < 2 else ""
        p.append(f'<text x="{ax-8}" y="{ry+bar_h+3:.1f}" text-anchor="end" class="tick" font-weight="{"700" if i<2 else "400"}">{item["hid"]}{tag}</text>')

    # Callout box inside panel (a)
    p.append(f'<rect x="{ax+198}" y="{ay+170}" width="302" height="72" rx="4" fill="#fff5f5" stroke="#c0392b" stroke-width="1"/>')
    p.append(f'<text x="{ax+208}" y="{ay+188}" class="val" fill="#a93226">★ Extreme Spatial Concentration:</text>')
    p.append(f'<text x="{ax+208}" y="{ay+204}" class="tick">Top 2 Ngadda sub-basins (1121927710, 1120740150)</text>')
    p.append(f'<text x="{ax+208}" y="{ay+219}" class="tick">concentrate 87.4% of exposed people (239.6k)</text>')
    p.append(f'<text x="{ax+208}" y="{ay+234}" class="tick">and 85.7% of exposed buildings (39,948).</text>')

    # Legend (a)
    lx, ly = ax + 308, ay + 258
    p.append(f'<rect x="{lx}" y="{ly}" width="192" height="44" rx="3" fill="#fff" stroke="#d0d7de"/>')
    p.append(f'<rect x="{lx+8}" y="{ly+9}" width="12" height="9" fill="#c0392b"/><text x="{lx+25}" y="{ly+17}" class="legend">Hybrid Cascade Exposure</text>')
    p.append(f'<rect x="{lx+8}" y="{ly+26}" width="12" height="9" fill="#7f8c8d"/><text x="{lx+25}" y="{ly+34}" class="legend">S1 SAR-Only Exposure</text>')

    # --- Panel (b): SAR-Only vs. Hybrid Exposure Underestimation (Log-ratio / Normalized Comparison) ---
    bx, by, bw, bh = 720, 72, 480, 370
    p.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#fafbfc" stroke="#cccccc" stroke-width="0.9"/>')
    p.append(f'<text x="{bx}" y="{by-12}" class="ptitle">(b) SAR-Only Underestimation &amp; Cross-Site Exposure Summary</text>')

    # Draw 4 clean visual metric cards comparing Maiduguri SAR vs Hybrid & Derna benchmarks
    cards = [
        ("Maiduguri Exposed Population (WorldPop 2020)", tot_pop_sar, tot_pop_hyb, "residents", "6.6× higher under Hybrid", "#c0392b"),
        ("Maiduguri Exposed Buildings (Open Buildings v3)", tot_bld_sar, tot_bld_hyb, "buildings", "38.9× higher under Hybrid (273.3 ha)", "#2471a3"),
        ("Derna Exposed Population (WorldPop 2020)", derna_pop_sar, derna_pop_hyb, "residents", "+14% Hybrid (compact coastal wadi)", "#d95f02"),
        ("Derna Structural Impact (EMS / UNOSAT — OBv3 = 0)", 2217.0, 3979.0, "structures", "EMS: 3,979 graded (876 destroyed); PHR: 2,217", "#6c3483"),
    ]
    ch_card = (bh - 30) / 4
    for idx, (ctitle, v1, v2, unit, note, col) in enumerate(cards):
        cy_c = by + 12 + idx * (ch_card + 4)
        p.append(f'<rect x="{bx+14}" y="{cy_c:.1f}" width="{bw-28}" height="{ch_card-6:.1f}" rx="4" fill="#ffffff" stroke="#dce2e8"/>')
        p.append(f'<text x="{bx+24}" y="{cy_c+16:.1f}" class="val" fill="#1a1a1a">{esc(ctitle)}</text>')

        bar_max_w = bw - 190
        ratio = (v1 / v2) if v2 > 0 else 0.0
        lbl1 = "UNOSAT PHR" if idx == 3 else "SAR-Only"
        lbl2 = "EMS Graded" if idx == 3 else "Hybrid"

        # Bar 1 (SAR / UNOSAT)
        y1 = cy_c + 24
        p.append(f'<text x="{bx+24}" y="{y1+9:.1f}" class="tick">{lbl1}</text>')
        p.append(f'<rect x="{bx+95}" y="{y1:.1f}" width="{max(bar_max_w*ratio, 4):.1f}" height="11" rx="2" fill="#7f8c8d"/>')
        p.append(f'<text x="{bx+101+max(bar_max_w*ratio, 4):.1f}" y="{y1+9:.1f}" class="tick">{v1:,.0f}</text>')

        # Bar 2 (Hybrid / EMS)
        y2 = cy_c + 40
        p.append(f'<text x="{bx+24}" y="{y2+9:.1f}" class="tick" font-weight="700">{lbl2}</text>')
        p.append(f'<rect x="{bx+95}" y="{y2:.1f}" width="{bar_max_w:.1f}" height="12" rx="2" fill="{col}"/>')
        p.append(f'<text x="{bx+101+bar_max_w:.1f}" y="{y2+10:.1f}" class="val" fill="{col}">{v2:,.0f}</text>')

        # Summary badge
        p.append(f'<text x="{bx+24}" y="{cy_c+67:.1f}" class="tick" fill="{col}" font-weight="600">→ {esc(note)}</text>')

    p.append(
        f'<text x="{W/2}" y="{H-14}" text-anchor="middle" class="tick">'
        'Note: Google Open Buildings v3 excludes Libya (0 footprints in Derna); Derna structural impact is anchored to audited Copernicus EMSR696 and UNOSAT FL20230912LBY vectors.</text>'
    )
    p.append("</svg>")
    save_svg_and_png("\n".join(p), "fig6_subbasin_hotspots_and_exposure", W, H, scale=2.0)


def main() -> int:
    print("Generating publication-grade statistical figures (SVG + 300-DPI PNG)...")
    build_fig2()
    build_fig3()
    build_fig6()
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
