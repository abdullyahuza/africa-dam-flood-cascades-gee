# Data Sources & Validation Download Catalog

All primary satellite, terrain, hydrological, and exposure layers are **natively hosted in Google Earth Engine (GEE)**. Only the **independent validation shapefiles** (Copernicus EMS and UNOSAT) need to be downloaded locally and uploaded as GEE Table Assets.

---

## 1. Native Google Earth Engine (GEE) Datasets

| Layer | Dataset | GEE Asset / Collection ID | Resolution | Role in Framework |
|---|---|---|---|---|
| **Rainfall (Long-Term)** | CHIRPS Daily v2.0 | `UCSB-CHG/CHIRPS/DAILY` | ~5.5 km | 2001–2023 climatology & daily rainfall anomalies |
| **Rainfall (Sub-Daily)** | GPM IMERG v07 | `NASA/GPM_L3/IMERG_V07` | ~11 km (30-min) | Storm peak intensity (especially Storm Daniel & Maiduguri peak) |
| **Radar Flood Mapping** | Sentinel-1 SAR GRD | `COPERNICUS/S1_GRD` | 10 m | Pre/event VV & VH backscatter change (all-weather) |
| **Optical Water & Scour** | Sentinel-2 SR Harmonized | `COPERNICUS/S2_SR_HARMONIZED` | 10–20 m | Pre-breach reservoir MNDWI time series + post-event scour/mud change |
| **Elevation / Terrain** | Copernicus DEM GLO-30 | `COPERNICUS/DEM/GLO30` | 30 m | Elevation, slope, curvature, canyon/valley confinement |
| **Hydrology / HAND** | MERIT Hydro v1.0.1 | `MERIT/Hydro/v1_0_1` | 90 m | HAND (`hnd`), flow accumulation (`upa`), drainage width |
| **Basin Boundaries** | WWF HydroBASINS Global | `WWF/HydroSHEDS/v1/Basins/hybas_10` & `hybas_12` | Vector | Sub-basin AOI delineation & hotspot aggregation |
| **Land Cover** | ESA WorldCover v200 (2021) | `ESA/WorldCover/v200` | 10 m | Urban, cropland, bare-ground stratification & impact accounting |
| **Permanent Water** | JRC Global Surface Water v1.4 | `JRC/GSW1_4/GlobalSurfaceWater` | 30 m | Permanent water & seasonality masking |
| **Building Footprints** | Google Open Buildings v3 | `GOOGLE/Research/open-buildings/v3/polygons` | Vector | Direct count & area of exposed buildings per sub-basin |
| **Population** | WorldPop Global 100 m | `WorldPop/GP/100m/pop` | 100 m | Exposed population estimates per hazard zone |
| **Soil Texture (Optional)** | OpenLandMap Soil Texture | `OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02` | 250 m | Soil infiltration / runoff conditioning proxy |

---

## 2. External Independent Validation Datasets (Download & Upload to GEE)

### A. Maiduguri, Nigeria (Alau Dam Breach — 10 September 2024)
1. **Copernicus EMS Rapid Mapping — `EMSR753` (Maiduguri Flood, Nigeria)**
   - **Portal:** https://emergency.copernicus.eu/mapping/list-of-components/EMSR753
   - **Key vector layers inside ZIP:** `*_observedEventA.shp` (flood extent polygons), `*_builtUpP.shp` / `*_builtUpA.shp` (damaged/affected buildings), `*_areaOfInterestA.shp`.
2. **UNOSAT / HDX — Nigeria Floods 2024 (`FL20240902NGA`)**
   - **HDX Live / Overview:** https://data.humdata.org/dataset/unosat-live-web-map-floods-in-nigeria-2024
   - **HDX 5–9 Sep 2024 Extent:** https://data.humdata.org/dataset/satellite-detected-water-extents-from-5-to-9-september-2024-over-nigeria
   - **UNOSAT Portfolio (check latest Borno/Maiduguri Sep 2024 release):** https://data.humdata.org/organization/unosat
   - **Formats:** Zipped Shapefile (`.shp`) and Geodatabase (`.gdb`).

### B. Derna, Libya (Storm Daniel & Twin-Dam Failure — 10–11 September 2023)
1. **Copernicus EMS Rapid Mapping — `EMSR696` (Flood in North-Eastern Libya / Derna)**
   - **Portal:** https://emergency.copernicus.eu/mapping/list-of-components/EMSR696
   - **Key vector layers inside ZIP:** `*_observedEventA.shp` (delineated flood/scour zone), `*_builtUpP.shp` / grading polygons (destroyed / damaged buildings).
2. **UNOSAT / HDX — Derna Flood Impact Assessments (`FL20230912LBY`)**
   - **Derna City Impact (HDX):** https://data.humdata.org/dataset/flood-impact-assessment-in-derna-city-east-province-libya
   - **Derna City Centre Impact (HDX):** https://data.humdata.org/dataset/flood-impact-assessment-in-derna-city-centre-east-province-libya
   - **Derna Dams Impact (HDX):** https://data.humdata.org/dataset/flood-impact-assessment-in-derna-dams-east-province-libya
   - **Direct UNOSAT Shapefiles (verify availability):**
     - City Centre: `https://unosat.org/static/unosat_filesystem/3672/FL20230912LBY_SHP.zip`
     - Dams: `https://unosat.org/static/unosat_filesystem/3677/FL20230912LBY_SHP.zip`

### C. Optional Nigeria Companion Case — Mokwa, Niger State (28–29 May 2025)
- **UNOSAT / HDX — `FL20250601NGA`:** Search `FL20250601NGA` on https://data.humdata.org/organization/unosat (high-resolution GeoEye-1 water footprint and structural damage assessment over Mokwa).
- **Historical Nigeria Basin Reference (Optional):** Oct 2022 Niger–Benue megaflood `FL20221019NGA` — https://data.humdata.org/dataset/satellite-detected-water-extents-between-19-and-23-october-2022-over-nigeria

---

## 3. Local Storage & GEE Upload Convention

1. Download the raw ZIP files into `data/raw/`:
   - `data/raw/EMSR753_maiduguri.zip`
   - `data/raw/FL20240902NGA_maiduguri.zip`
   - `data/raw/EMSR696_derna.zip`
   - `data/raw/FL20230912LBY_derna_city.zip`
   - `data/raw/FL20230912LBY_derna_dams.zip`
2. Clean/standardize CRS to `EPSG:4326` (WGS 84) and inspect attribute schemas in `scripts/prepare_validation_data.py`.
3. Upload cleaned shapefiles to your GEE Assets folder (e.g., `projects/<your-gee-project>/assets/africa_cascades/`) and paste their asset IDs into `gee/00_config_study_areas.js`.
