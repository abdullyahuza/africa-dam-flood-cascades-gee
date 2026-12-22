# Africa Dam-Failure & Extreme-Rainfall Cascading Flood Hazards (GEE)

A reproducible Google Earth Engine (GEE) and zero-dependency Python framework for cloud-native multi-sensor mapping, validation, and sub-basin exposure accounting of extreme-rainfall and dam-failure cascading urban flood hazards in semi-arid Africa.

## Study Areas

1. **Maiduguri, Borno State, Nigeria (`NGA_MAIDUGURI_2024`)**: Alau Dam breach and Ngadda River urban flood cascade (**10 September 2024**), spanning 22 HydroBASINS Level 12 sub-basins (`2,886.7 km²`).
2. **Derna, Cyrenaica, Libya (`LBY_DERNA_2023`)**: Storm Daniel and Wadi Derna twin-dam (Abu Mansour and Al-Bilad) failure cascade (**10–11 September 2023**), spanning 10 HydroBASINS Level 12 sub-basins (`1,587.7 km²`).

## Pipeline Overview

All remote sensing, terrain, validation, and exposure analyses are implemented in a single self-contained GEE script ([gee/africa_dam_flood_cascades_pipeline.js](gee/africa_dam_flood_cascades_pipeline.js)) organized into seven sequential stages:

- **Stage 0 (Watershed & Dam Geometry)**: HydroBASINS Level 12 (`WWF/HydroSHEDS/v1/Basins/hybas_12`) basin delineation anchored on Copernicus EMS-verified dam breach coordinates.
- **Stage 1 (Hydrometeorology & Reservoir Dynamics)**: Multi-product precipitation analysis using CHIRPS v2.0 Daily and GPM IMERG v07, paired with Sentinel-2 MNDWI pre- and post-breach reservoir surface area tracking.
- **Stage 2 (Cascading Susceptibility — CRFCI)**: Tile-safe Cascading Rainfall-Flood Corridor Index integrating FABDEM/SRTM elevation, MERIT Hydro HAND confinement, topographic wetness, slope, and O(1) pixelwise downstream dam-corridor attenuation.
- **Stage 3 (Multi-Sensor Hybrid Flood & Scour Fusion)**: Sentinel-1 GRD SAR change detection (bounded Otsu thresholding) fused with Sentinel-2 optical water (MNDWI/NDWI) and urban/wadi scour-change detection (dNBR/dNDVI/dBSI).
- **Stage 4 (Single-Pass Stratified Validation)**: Confusion-matrix evaluation (IoU, F1, Precision, Recall, FAR, Cohen's kappa) across land-cover strata and graded building-damage hit rates against Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) benchmarks.
- **Stage 5 (Hazard Zoning & Exposure — PCUFZ)**: Four-class Post-Cascade Urban Flood Zoning combined with sub-basin exposure accounting using WorldPop 2020, ESA WorldCover v200, and Google Open Buildings v3.
- **Stage 6 (Reproducible Exports)**: Automated Google Drive export of 22 tabular CSV summaries and 30 m / 20 m GeoTIFF rasters.

## Summary of Key Results

| Metric | Maiduguri 2024 (`EMSR753`) | Derna 2023 (`EMSR696` / `UNOSAT PHR`) |
| :--- | :--- | :--- |
| Study area (HydroBASINS L12) | 22 sub-basins (`2,886.7 km²`) | 10 sub-basins (`1,587.7 km²`) |
| Peak daily / hourly IMERG rainfall | `26.4 mm` / `15.4 mm/hr` | `90.6 mm` mean (`173.8 mm` max) / `61.6 mm/hr` |
| Overall validation F1 (SAR-only -> Hybrid) | `0.405 -> 0.726` (`IoU: 0.254 -> 0.570`) | `0.259 -> 0.348` (`IoU: 0.149 -> 0.211`) |
| Urban stratum validation F1 (SAR-only -> Hybrid) | `0.033 -> 0.585` (`18x` gain) | `0.199 -> 0.260` (`0.305` ALL F1 vs. UNOSAT PHR) |
| Graded damaged-building hit rate (exact / 30 m) | `0.6% -> 33.0%` / `46.1%` (`55x` exact) | `12.2% -> 15.9%` / `31.2%` |
| Hybrid-exposed population (vs. SAR-only) | `274,091` (`6.6x` SAR-only) | `2,723` (`107` in PCUFZ Class 4) |
| Hybrid-exposed Open Buildings v3 (vs. SAR-only) | `46,622` (`38.9x` SAR-only) | No Open Buildings v3 coverage in Libya (`3,979` EMS graded) |

## Repository Structure

```text
africa-dam-flood-cascades-gee/
├── README.md                                  # Project overview and reproduction guide
├── LICENSE                                    # MIT License
├── .gitignore                                 # Ignores raw ZIPs, GeoTIFFs, local caches, and unpublished docs
├── data/
│   ├── DATA_SOURCES_AND_DOWNLOADS.md          # Exact GEE asset IDs and Copernicus EMS / HDX endpoints
│   ├── raw/                                   # API catalog metadata and SHA-256 download manifest
│   └── processed/                             # Audited shapefile reports (JSON and Markdown)
├── gee/
│   └── africa_dam_flood_cascades_pipeline.js  # Self-contained GEE pipeline (Stages 0-6)
├── scripts/
│   ├── download_validation_data.py            # Copernicus EMS + HDX/UNOSAT validation downloader
│   ├── prepare_validation_data.py             # Pure-Python SHP/DBF/PRJ auditor & GEE upload packager
│   ├── generate_figures.py                    # Publication charts (Figures 2, 3, and 6)
│   └── render_spatial_maps.py                 # Framed multi-panel GeoTIFF spatial maps (Figures 1, 4, and 5)
├── outputs/                                   # 22 canonical GEE-exported CSV tables (11 per site)
└── figures/                                   # 6 publication-grade figures & spatial maps (300 DPI PNG + SVG)
```

## Reproducibility Guide

### 1. Download and Package Validation Shapefiles

All Python scripts rely strictly on the Python 3.10+ standard library (with system `libtiff`, `librsvg`, and `libcairo` shared libraries used only for local GeoTIFF decoding and SVG-to-PNG rasterization).

```bash
python3 scripts/download_validation_data.py
python3 scripts/prepare_validation_data.py
```

This downloads the official Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT/HDX (`FL20230912LBY`, `FL20240902NGA`) vector archives, verifies SHA-256 checksums, audits geometry and attribute schemas, and writes ready-to-upload `EPSG:4326` ZIP bundles to `data/processed/gee_upload/`.

### 2. Run the Google Earth Engine Pipeline

1. Upload the 7 required validation shapefile ZIPs (`EMSR753_maiduguri_{aoi,flood,damage}`, `EMSR696_derna_{aoi,flood,damage}`, and `FL20230912LBY_derna_phr_flood`) into a Google Earth Engine asset folder.
2. Open [gee/africa_dam_flood_cascades_pipeline.js](gee/africa_dam_flood_cascades_pipeline.js) in the Google Earth Engine Code Editor.
3. Update `GEE_ASSET_ROOT` near the top of the script to your GEE asset folder path.
4. Click **Run** to execute Stages 0–6 and start the Google Drive export tasks in the **Tasks** tab.
5. Download the exported CSV tables and GeoTIFF rasters into `./outputs/`.

### 3. Regenerate Figures and Spatial Maps

The 22 canonical CSV tables are already included in `outputs/`, so statistical figures can be reproduced immediately without re-running GEE:

```bash
python3 scripts/generate_figures.py
```

Once the exported GeoTIFF rasters from Stage 6 are placed in `outputs/`, regenerate the framed spatial maps:

```bash
python3 scripts/render_spatial_maps.py
```

## Authors

- **Abdulrazak Yahuza** (Corresponding Author) — Department of Computer Science, Federal University of Technology and Vocational Studies, Kaduna (formerly Kaduna Polytechnic), Kaduna, Nigeria (`yahuza.abdulrazak@kadunapolytechnic.edu.ng`)
- **Francis Eneojo Odubi** — Department of Computer Science, Federal University of Technology and Vocational Studies, Kaduna, Nigeria
- **Fahad Zayyad Rafindadi** — Department of Computer Science, Federal University of Technology and Vocational Studies, Kaduna, Nigeria
- **Ismail Muhammed Auwal** — Department of Information Technology, Bayero University Kano, Kano, Nigeria

## License

This project is released under the [MIT License](LICENSE). All external satellite datasets (Copernicus Sentinel-1/2, CHIRPS, GPM IMERG, HydroSHEDS, WorldPop, ESA WorldCover, Google Open Buildings v3) and emergency validation vectors (Copernicus EMS, UNOSAT/HDX) remain subject to their respective open-data licenses.
