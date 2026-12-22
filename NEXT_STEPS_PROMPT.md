# Next Steps & Handoff Prompt

Use this checklist when you open a new session in `/home/ayahuza/research/africa-dam-flood-cascades-gee/`.

---

## Step-by-Step Checklist

1. **Validation Shapefiles (Done):**
   - Downloaded Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT (`FL20230912LBY`, `FL20240902NGA`) via `scripts/download_validation_data.py`.
   - Audited and packaged 12 clean `EPSG:4326` GEE upload `.zip` bundles in `data/processed/gee_upload/` via `scripts/prepare_validation_data.py`.
2. **Upload Validation Assets to GEE:**
   - Upload the `.zip` files in `data/processed/gee_upload/` to `projects/<YOUR_GEE_PROJECT>/assets/africa_cascades/`.
3. **Run All-in-One GEE Pipeline (`gee/africa_dam_flood_cascades_pipeline.js`):**
   - Paste `gee/africa_dam_flood_cascades_pipeline.js` into a single GEE Code Editor script, set `GEE_ASSET_ROOT`, inspect `NGA_MAIDUGURI_2024` and `LBY_DERNA_2023`, then set `RUN_STAGE_4_VALIDATION = true` and `ENABLE_EXPORTS = true` to export all CSVs & GeoTIFFs to Google Drive (`africa-dam-flood-cascades/`).
4. **Render Figures & Compile Manuscript:**
   - Download exported CSVs/GeoTIFFs into `outputs/`, then build Python figure/map rendering scripts (`scripts/generate_figures.py`, `scripts/render_spatial_maps.py`) and classic academic `.docx` builder (`scripts/build_manuscript_docx.py`).
5. **Initialize Git & Push to GitHub** when ready (`git init`, create new repo via `gh repo create`).

---

## Copy-Paste Starter Prompt for Your Next Session

> Study this workspace (`/home/ayahuza/research/africa-dam-flood-cascades-gee`). Read `README.md`, `docs/RESEARCH_PROPOSAL_AND_PLAN.md`, `data/DATA_SOURCES_AND_DOWNLOADS.md`, and `gee/00_config_study_areas.js`. Let's begin Phase 1: download/audit the Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT (`FL20240902NGA`, `FL20230912LBY`) validation shapefiles, refine the HydroBASINS AOIs, and build Stages 1–3 of the Google Earth Engine scripts.
