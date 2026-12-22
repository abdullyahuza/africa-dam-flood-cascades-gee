# Africa Dam-Failure & Extreme-Rainfall Cascading Flood Hazards (GEE)

A reproducible Google Earth Engine (GEE) comparative framework for analyzing **extreme-rainfall and dam-failure cascading urban flood hazards** in semi-arid Africa:

1. **Maiduguri, Borno State, Nigeria** — *Alau Dam breach & Ngadda River urban flood cascade* (**10 September 2024**)
2. **Derna, Cyrenaica, Libya** — *Storm Daniel & Wadi Derna twin-dam (Abu Mansour & Al-Bilad) failure cascade* (**10–11 September 2023**)
3. *(Optional Nigeria companion case)* **Mokwa, Niger State, Nigeria** — *Extreme rainfall & local dam/embankment flash-flood cascade* (**28–29 May 2025**)

## Why This Study Was Selected
- **Nigeria-anchored, Pan-African impact:** Centers Nigeria's most severe recent urban cascading flood disaster (Maiduguri 2024) in a direct comparative Q1 design alongside North Africa's deadliest dam-failure disaster one year earlier (Derna 2023).
- **Strongest open validation data (2023–2025):** Both primary sites have official, co-temporal **Copernicus EMS** (`EMSR753`, `EMSR696`) and **UNOSAT / HDX** (`FL20240902NGA`, `FL20230912LBY`) vector flood and damage-grade shapefiles—eliminating validation bottlenecks.
- **Direct methodological upgrade over our Malaysia–Bangladesh GEE pipeline:** Reuses the modular GEE + HydroBASINS + Python cartography architecture while adding **pre-breach reservoir swelling dynamics** (Sentinel-2 MNDWI), **urban SAR + optical hybrid change detection**, and **building/population exposure accounting** via **Google Open Buildings v3** and **WorldPop** (native in GEE).

## Project Structure

```text
africa-dam-flood-cascades-gee/
├── README.md                              # Project overview & quickstart
├── NEXT_STEPS_PROMPT.md                   # Ready-to-use handoff checklist & session starter prompt
├── .gitignore                             # Clean ignore rules (OS, Python, .docx, large archives)
├── docs/
│   └── RESEARCH_PROPOSAL_AND_PLAN.md      # Full research design, 6-stage GEE architecture & target journals
├── data/
│   └── DATA_SOURCES_AND_DOWNLOADS.md      # Exact GEE dataset IDs + Copernicus EMS & UNOSAT/HDX links
├── gee/
│   └── africa_dam_flood_cascades_pipeline.js  # Self-contained all-in-one GEE pipeline (Stages 0–6)
├── scripts/
│   ├── download_validation_data.py        # Copernicus EMS + HDX/UNOSAT validation downloader
│   └── prepare_validation_data.py         # Zero-dependency SHP/DBF auditor & EPSG:4326 packager
├── outputs/                               # Exported GEE CSVs & GeoTIFFs (Drive folder: africa-dam-flood-cascades)
└── figures/                               # Publication-grade figures & spatial maps
```

## Quickstart (How to Continue)
1. Open a new coding/research session in this directory (`/home/ayahuza/research/africa-dam-flood-cascades-gee`).
2. Read [docs/RESEARCH_PROPOSAL_AND_PLAN.md](docs/RESEARCH_PROPOSAL_AND_PLAN.md) and [data/DATA_SOURCES_AND_DOWNLOADS.md](data/DATA_SOURCES_AND_DOWNLOADS.md).
3. Use [NEXT_STEPS_PROMPT.md](NEXT_STEPS_PROMPT.md) to kick off Phase 1 (downloading the Copernicus EMS / UNOSAT validation shapefiles and building GEE Stages 1–6).
