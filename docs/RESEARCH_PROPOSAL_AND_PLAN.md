# Research Proposal & Technical Execution Plan

## 1. Working Title
**Comparative Cloud-Based Assessment of Extreme-Rainfall and Dam-Failure Cascading Urban Flood Hazards in Semi-Arid Africa: Maiduguri (Nigeria, 2024) and Derna (Libya, 2023)**

*(Alternative shorter title: Climate Extremes Meet Aging Dams: A Comparative Google Earth Engine Framework for Cascading Urban Flood Hazards and Exposure in Semi-Arid Africa)*

---

## 2. Motivation & Scientific Novelty
Semi-arid African watersheds are increasingly experiencing **compound hydro-infrastructure cascades**, where rare, high-intensity precipitation anomalies overwhelm aging or poorly maintained earthen/rockfill dams, releasing catastrophic urban flood waves into densely settled downstream floodplains and wadis.

- **Maiduguri, Nigeria (10 September 2024):** Intense seasonal and short-duration rainfall across the Ngadda River catchment combined with structural failure/breach of the **Alau Dam** (~20 km south of Maiduguri) inundated roughly 40–50% of Maiduguri, displacing >400,000 residents, submerging IDP camps, hospitals, bridges, and urban agriculture, and triggering secondary public-health hazards.
- **Derna, Libya (10–11 September 2023):** Mediterranean **Storm Daniel** dropped extreme rainfall over the steep, karstic Wadi Derna catchment, causing the sequential overnight collapse of the **Abu Mansour (upper)** and **Al-Bilad (lower)** dams and sending a high-energy debris-laden flood wave directly through central Derna into the Mediterranean Sea.

### Why Compare These Two Cases?
| Dimension | Maiduguri, Nigeria (Sep 2024) | Derna, Libya (Sep 2023) |
|---|---|---|
| **Climatic Regime** | Semi-arid Sahel (West African Monsoon anomaly) | Semi-arid Mediterranean coast (Medicane / Storm Daniel) |
| **Watershed Geomorphology** | Low-relief alluvial basin (Ngadda River → Lake Chad Basin) | Steep, incised coastal canyon / wadi (Wadi Derna → Mediterranean) |
| **Dam-Cascade Mechanism** | Single earthen/spillway breach (Alau Dam) → prolonged, wide lateral urban inundation | Sequential twin-dam failure (Abu Mansour → Al-Bilad) → brief, high-velocity destructive surge |
| **Remote Sensing Challenge** | Prolonged standing water + urban SAR double-bounce occlusion | Rapid flood recession (hours) → requires optical/SAR urban damage & sediment-scour proxies |
| **Open Validation Data** | Copernicus EMS `EMSR753` + UNOSAT `FL20240902NGA` | Copernicus EMS `EMSR696` + UNOSAT `FL20230912LBY` |

**Core Research Questions:**
1. **Trigger & Preconditioning:** How extreme were the multi-day rainfall anomalies (CHIRPS / GPM IMERG) and pre-breach upstream reservoir surface-area dynamics (Sentinel-2 MNDWI) preceding the Alau Dam (2024) and Wadi Derna (2023) failures?
2. **Multi-Sensor Detection Across Contrasting Flow Regimes:** How do Sentinel-1 SAR backscatter-change methods and Sentinel-2 optical water/change indices compare between a **slow-draining low-relief urban flood** (Maiduguri) and a **rapid-recession steep-wadi surge** (Derna) when validated against Copernicus EMS and UNOSAT footprints?
3. **Sub-Basin Cascading Hazard & Exposure:** Which HydroBASINS sub-basins exhibit the highest coupled **hydro-geomorphic runoff-convergence susceptibility + observed/proxied flood impact**, and how many buildings (Google Open Buildings v3), residents (WorldPop), and hectares of urban/cropland (ESA WorldCover) were exposed?

---

## 3. Upgraded 6-Stage Google Earth Engine (GEE) Architecture

This framework directly generalizes and upgrades the modular 5-stage `cascading-hazards-gee` architecture:

### Stage 0 — Configuration & Study-Area Delineation (`gee/00_config_study_areas.js`)
- Define AOIs via **WWF HydroBASINS Africa (`hybas_af_lev09_v1c` / `lev10`)** enclosing the Ngadda–Maiduguri catchment and the Wadi Derna catchment.
- Store verified dam/reservoir coordinates, pre-event baseline windows, event peak windows, post-event recovery windows, and 2001–2023 rainfall climatology parameters.
- Export all outputs cleanly to Google Drive folder `'africa-dam-flood-cascades'`.

### Stage 1 — Hydrometeorological Trigger & Pre-Breach Reservoir Dynamics (`gee/01_rainfall_and_reservoir.js`)
- **Rainfall Trigger:** Compute 1-day, 3-day, 7-day, and 30-day cumulative rainfall, peak daily intensity, and standardized anomalies ($z$-scores and % of 2001–2023 climatological mean) using **CHIRPS Daily** and **GPM IMERG v07**.
- **Pre-Breach Reservoir Monitoring (New!):** Track monthly and bi-weekly **Sentinel-2 MNDWI** water surface area inside Alau Reservoir (2020–2024) and Abu Mansour / Wadi Derna impoundment zones (2020–2023) to quantify pre-failure storage/inflow anomalies and post-breach drawdown.

### Stage 2 — Watershed Runoff-Convergence & Cascading Susceptibility (`gee/02_watershed_susceptibility.js`)
- Derive a **Catchment Runoff & Flash-Flood Conditioning Index (CRFCI)** at 30 m using:
  - **Copernicus DEM GLO-30** (slope, curvature, topographic roughness)
  - **MERIT Hydro v1.0.1** (HAND — Height Above Nearest Drainage, upstream drainage area, Topographic Wetness Index / Stream Power Index)
  - **ESA WorldCover v200 (2021)** (impervious urban surface, bare soil, vegetation cover)
  - **OpenLandMap / SoilGrids** (soil texture / clay–sand hydrologic group proxy)
  - **Event rainfall anomaly** (from Stage 1)
  - **Hydrologic distance downstream from dam breach point** along MERIT Hydro flow paths / valley floor.

### Stage 3 — Multi-Sensor Flood & Urban Cascade Footprint Detection (`gee/03_flood_and_damage_detection.js`)
- **Sentinel-1 GRD SAR (VV + VH, orbit-separated, Float32):** Pre-event dry/normal median vs. event/post-event backscatter difference (`diff_VH`, `diff_VV`), Otsu + calibrated fixed thresholds, permanent-water masking (JRC GSW v1.4), and HAND slope-shadow masking.
- **Sentinel-2 Optical Hybrid Layer (Crucial for Derna & Urban Maiduguri!):**
  - `dMNDWI` (surface water expansion)
  - `dNDVI` & `dNDBI` / **Normalized Difference Mud/Sediment & Scour Index** to capture **rapidly receded wadi scour and mud deposition** in Derna (where water drained into the sea before the next SAR overpass) and **urban built-up areas** where SAR double-bounce suppresses open-water backscatter drops.
- **SAR Coherence / Intensity-Variance Urban Change Proxy:** Quantify built-up disruption where open-water SAR underperforms.

### Stage 4 — Independent Validation (`gee/04_validation.js`)
- Validate Stage 3 footprints against independent operational crisis maps uploaded as GEE assets:
  - **Maiduguri:** Copernicus EMS `EMSR753` (`observedEventA` flood extent + grading) & UNOSAT `FL20240902NGA`.
  - **Derna:** Copernicus EMS `EMSR696` (`observedEventA` flood extent + damage grading) & UNOSAT `FL20230912LBY` (city center + dams).
- Report full confusion-matrix metrics (**IoU/CSI, F1, Precision, Recall/POD, False Alarm Ratio, Cohen's Kappa**) stratified by **land-cover class** (urban vs. cropland vs. bare/wadi) to explicitly demonstrate the **SAR vs. Optical-Hybrid urban detection gap**.

### Stage 5 — HydroBASINS Hotspot Zoning & Human/Asset Exposure (`gee/05_hotspots_and_exposure.js`)
- Combine Stage 2 (watershed susceptibility) + Stage 3 (multi-sensor flood/scour footprint) into a 4-class **Potential Cascading Urban Flood Hazard Zone (PCUFZ)** map (preserving strict **non-causality framing** where satellite overlap indicates *potential* hazard exposure).
- Aggregate per **HydroBASINS sub-basin** and per **urban administrative ward**:
  - **Exposed buildings** via **Google Open Buildings v3** (`GOOGLE/Research/open-buildings/v3/polygons`, confidence >= 0.75)
  - **Exposed population** via **WorldPop Global Project Population Data** (`WorldPop/GP/100m/pop`)
  - **Affected cropland & built-up area** via **ESA WorldCover v200**.

### Stage 6 — Cartographic Exports, Publication Figures & Manuscript (`gee/06_export_maps.js` + `scripts/`)
- Export RGB hazard/exposure GeoTIFFs (30–60 m, Float32/Byte memory-safe settings) and sub-basin hotspot CSVs to Google Drive (`africa-dam-flood-cascades/`).
- Render framed cartographic maps, comparative validation plots, reservoir time-series figures, and exposure bar charts via zero-dependency Python scripts.
- Draft and compile publication-ready manuscript (`.md` + classic booktabs `.docx`).

---

## 4. Optional Nigeria-Only Companion Case: Mokwa, Niger State (May 2025)
If you later prefer a **100% Nigeria comparative paper** (or want to add a **3rd out-of-sample temporal generalization test**):
- **Event:** **28–29 May 2025**, Mokwa town, Niger State (~9.29° N, 5.05° E) — extreme overnight rainfall + local dam & railway embankment collapse causing catastrophic flash flooding.
- **Validation:** UNOSAT `FL20250601NGA` (GeoEye-1 / high-resolution water footprint & damaged structures on HDX).

---

## 5. Methodological Safeguards (Learned from Prior Work)
1. **GEE Memory Discipline:** Always cast merged Sentinel-1 bands to `.toFloat()`, avoid unnecessary `.reproject(proj30)` before `fastDistanceTransform`, use `tileScale: 4–8` on `reduceRegions`, and keep `fastDistanceTransform` neighborhood radii <= 64 px.
2. **Orbit-Consistent SAR:** Separate ascending and descending Sentinel-1 passes before differencing to prevent viewing-geometry artifacts.
3. **Honest Urban & Rapid-Recession Limitations:** Explicitly contrast SAR open-water recall (strong in flat rural/peri-urban Maiduguri floodplains) vs. optical scour/sediment & change-detection recall (essential in steep, rapid-recession Derna and dense Maiduguri built-up cores).
4. **Non-Causality & Structural Attribution:** Remote sensing quantifies *co-located hydrometeorological anomalies, reservoir changes, and downstream flood/exposure footprints*; engineering root causes of dam failure are cited strictly from official/published hydrological and structural reports.

---

## 6. Target Peer-Reviewed Journals
1. *International Journal of Disaster Risk Reduction* (Elsevier, Q1)
2. *Remote Sensing of Environment* / *ISPRS Journal of Photogrammetry and Remote Sensing* (Elsevier, Q1 — if emphasizing multi-sensor SAR vs. optical-hybrid urban detection)
3. *Natural Hazards* (Springer, Q1/Q2)
4. *Science of the Total Environment* (Elsevier, Q1)
5. *Geomatics, Natural Hazards and Risk* (Taylor & Francis, Q1, Open Access)
