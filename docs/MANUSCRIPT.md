# A Cloud-Native Multi-Sensor Computing Framework for Extreme-Rainfall and Dam-Failure Cascading Urban Flood Hazards in Semi-Arid Africa

**Abdulrazak Yahuza\***

*Department of Computer Science, Kaduna Polytechnic, Kaduna, Nigeria*  
\*Corresponding author. E-mail: `yahuzaabdulrazak@gmail.com` | ORCID: `[Insert ORCID iD before upload]`

**Target Journal:** *Computers & Geosciences* (Elsevier — Computer Science: Information Systems / Computers in Earth Sciences, Subscription Route)

---

## Abstract

Semi-arid African watersheds are increasingly exposed to compound hydro-infrastructure cascades in which extreme precipitation interacts with aging earthen or rockfill dams to generate catastrophic downstream urban flooding. Although cloud-computing platforms such as Google Earth Engine (GEE) enable planetary-scale Earth observation processing, operational single-sensor synthetic aperture radar (SAR) pipelines suffer severe omission in dense built-up environments due to double-bounce scattering, fail during rapid-recession wadi surges, and frequently hit tiled memory and concurrent-aggregation bottlenecks during high-resolution regional exports. Here, we present an open-source, single-file, six-stage GEE cloud-computing framework coupled with a zero-dependency Python geospatial auditing and cartographic rendering suite, benchmarked across two contrasting semi-arid African dam-failure cascades: the **10 September 2024 Alau Dam breach in Maiduguri, Nigeria** (low-relief Sahelian alluvial basin; 22 HydroBASINS Level-12 sub-basins, 2,886.7 km²) and the **10–11 September 2023 Storm Daniel twin-dam collapse in Derna, Libya** (steep karstic Mediterranean wadi; 10 HydroBASINS Level-12 sub-basins, 1,587.7 km²).

The computational architecture introduces three key geospatial engineering advances: (i) an **O(1) pixelwise valley-confined dam-corridor proximity formulation** that eliminates >2-hour per-tile Dijkstra `cumulativeCost` bottlenecks in 30 m GEE exports (>100× speedup); (ii) a **single-pass multi-band confusion-matrix reduction** that collapses 16–20 stratified validation reductions into one aggregation; and (iii) an **orbit-separated Sentinel-1 SAR + Sentinel-2 optical water, turbidity, scour, and urban backscatter-disruption fusion pipeline** evaluated independently against audited Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) vector benchmarks. Stage 1 hydrometeorological diagnostics reveal sharply divergent triggers: Maiduguri experienced prolonged monsoonal saturation (251.6 mm 30-day CHIRPS mean; 144% of 2001–2023 normal) with Alau Reservoir sustained near capacity (19.8 km² in July 2024 before a 37% post-breach drawdown to 12.5 km²), whereas Derna's dry ephemeral impoundment (0.000 km² pre-event) was struck by a sub-daily medicane cloudburst (GPM IMERG peak 173.8 mm/day and 61.6 mm/hr—4× Maiduguri's peak intensity) that CHIRPS Daily severely underestimated (1.4 mm mean). Audited validation extents confirm 100.0% persistent standing water in Maiduguri (73.52 km²) versus 96.6% receded flood traces in Derna (6.24 km²). Consequently, single-sensor Sentinel-1 SAR open-water mapping collapsed in urban Maiduguri (F1 = 0.033, IoU = 0.017, 1.7% recall, 0.6% damaged-building hit rate), underestimating exposed residents by 6.6× (41,651 vs. 274,091) and exposed Google Open Buildings v3 structures by 38.9× (1,199 vs. 46,622). Multi-sensor hybrid fusion elevated overall Maiduguri accuracy to F1 = 0.726 (IoU = 0.570, Precision = 0.940, Cohen's $\kappa = 0.602$), raised urban F1 18-fold (0.585; cropland F1 = 0.789), and boosted damaged-building hit rates 55-fold (33.0% exact; 46.1% within 30 m). In rapid-recession Derna, where optical water-only recall fell to 1.8%, the hybrid detector improved IoU by +42% against Copernicus EMS (0.149 to 0.211; F1 = 0.348) and +61% against UNOSAT Pléiades (0.112 to 0.180; F1 = 0.305), raising 30 m damaged-building capture to 31.2%. Sub-basin hotspot zoning shows that two contiguous Ngadda sub-basins (`HYBAS_ID 1121927710` and `1120740150`) concentrate 87.4% of Maiduguri's exposed population (239,591) and 85.7% of exposed buildings (39,948), while documenting the exclusion of Libya from Google Open Buildings v3. All MIT-licensed source code and reproducible scripts are openly available on GitHub.

**Keywords:** Geospatial cloud computing; Google Earth Engine; Multi-sensor data fusion; Cascading flood hazards; Dam failure; Sentinel-1 SAR; Sentinel-2; HydroBASINS; Reproducible geoscientific software

---

## 1. Introduction

Compound hydro-meteorological and infrastructure disasters represent an escalating computational and analytical challenge across semi-arid Africa, where rapid informal floodplain urbanization intersects with aging water-retention structures and intensifying precipitation extremes (IPCC, 2021; Tellman et al., 2021; Zscheischler et al., 2018). Unlike purely pluvial or gradual riverine floods, **dam-failure cascading floods** convert multi-day catchment runoff or extreme convective cloudbursts into abrupt, high-energy waves that overwhelm downstream urban floodplains, bridges, hospitals, and residential corridors within hours (Boulange et al., 2021; Fluixá-Sanmartín et al., 2018). Two catastrophic disasters separated by exactly one year exemplify contrasting physical regimes and remote-sensing computational failure modes across semi-arid Africa:

1. **Maiduguri, Borno State, Nigeria (10 September 2024):** Following weeks of above-normal West African Monsoon rainfall across the Ngadda River catchment (Lake Chad Basin), structural breaching at the **Alau Dam** (~20 km southeast of central Maiduguri) inundated extensive urban districts, internally displaced person (IDP) camps, markets, and transport arteries, displacing hundreds of thousands of residents (Copernicus EMS, 2024; OCHA, 2024).
2. **Derna, Cyrenaica, Libya (10–11 September 2023):** Mediterranean **Storm Daniel** (a hybrid subtropical medicane) dropped extreme convective rainfall over the steep, incised karstic Wadi Derna watershed, triggering the sequential overnight collapse of the **Abu Mansour (upper)** and **Al-Bilad (lower)** rockfill-earthen dams and propelling a debris-laden surge through central Derna into the Mediterranean Sea (Copernicus EMS, 2023; UNOSAT, 2023; Zachariah et al., 2023).

Cloud-native geospatial computing platforms such as **Google Earth Engine (GEE)** enable rapid, repeatable multi-sensor hazard analysis at continental scale without proprietary GIS licenses or local cluster infrastructure (Gorelick et al., 2017; DeVries et al., 2020). Nevertheless, designing robust, transferable GEE workflows for dam-failure cascading floods across contrasting semi-arid environments exposes four unresolved algorithmic and geospatial software gaps:

- **Hydrometeorological Input Divergence & Pre-Breach Monitoring:** Automated hazard pipelines across Africa routinely rely on infrared-calibrated daily rainfall datasets such as CHIRPS Daily (Funk et al., 2015), yet their algorithmic reliability relative to sub-daily microwave/multi-satellite retrievals (GPM IMERG v07; Huffman et al., 2023) during coastal Mediterranean medicanes versus Sahelian monsoons—and their coupling with optical reservoir area time series (Sentinel-2 MNDWI; Xu, 2006)—has rarely been evaluated within a unified computational pipeline.
- **Urban Double-Bounce & Rapid-Recession Sensor Failures:** Conventional C-band Sentinel-1 SAR backscatter-drop algorithms perform reliably over open agricultural floodplains (Twele et al., 2016) but suffer catastrophic omission inside dense urban fabric where specular water–wall double-bounce maintains or amplifies radar return (Mason et al., 2014; Chini et al., 2019). Conversely, in steep coastal canyons like Derna, floodwaters drain to the sea within hours, leaving dry scour channels, mud deposits, and rubble rather than standing water—causing both SAR and optical open-water indices to fail unless fused with spectral scour, turbidity, and urban backscatter-disruption proxies.
- **Cloud-Execution Bottlenecks in Tiled Raster/Vector Pipelines:** Translating multi-stage susceptibility, validation, and building-exposure logic into high-resolution (20–30 m) GEE batch exports frequently triggers silent timeouts or memory limits—specifically when combining 50 km neighborhood solvers (`cumulativeCost`) with 30 m tiles, executing dozens of concurrent stratified `reduceRegion()` aggregations, or running unindexed spatial joins across hundreds of thousands of building footprints.
- **Exposure Underestimation & Open-Data Coverage Asymmetries:** Operationalizing satellite flood outputs into sub-basin disaster risk analytics requires linking hazard zones with HydroBASINS hydrology (Lehner & Grill, 2013), WorldPop demography (Tatem, 2017), and Google Open Buildings v3 (Sirko et al., 2021). Quantifying how urban SAR omission propagates into human and structural exposure—and auditing geographic coverage holes in global AI building inventories—is critical for trustworthy geospatial information systems.

To address these gaps, we design, optimize, and independently validate an open-source, single-file GEE computational framework paired with a zero-dependency Python validation and cartographic software suite. Using Maiduguri (2024) and Derna (2023) as contrasting testbeds against official Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT (`FL20230912LBY`) crisis footprints, we address three core questions:
1. **Trigger & Preconditioning Diagnostics:** How did event/antecedent precipitation retrievals (CHIRPS vs. GPM IMERG v07) and multi-year Sentinel-2 MNDWI reservoir dynamics differ between Alau Dam (2024) and Wadi Derna (2023)?
2. **Algorithmic Multi-Sensor Fusion Across Flow Regimes:** How much do orbit-separated SAR urban-disruption and Sentinel-2 water/scour/mud fusion layers improve stratified validation accuracy and damaged-building hit rates relative to single-sensor baselines?
3. **Computational Scalability, Sub-Basin Hotspots & Exposure Gaps:** How effectively do O(1) pixelwise routing and single-pass multi-band reductions eliminate GEE export bottlenecks, how sharply does exposure concentrate across HydroBASINS Level-12 sub-basins, and by what factor does SAR-only mapping underestimate urban exposure?

Throughout this study, we adhere to a **strict non-causality analytical framing**: satellite processing quantifies co-located hydrometeorological anomalies, reservoir area dynamics, watershed conditioning, and downstream flood/damage footprints, whereas engineering root causes of dam failures are cited strictly from official structural reports.

---

## 2. Study Areas and Data

### 2.1 Contrasting Semi-Arid African Dam-Cascade Testbeds

Watershed domains were delineated automatically in GEE using **WWF HydroSHEDS HydroBASINS Level-12** (`WWF/HydroSHEDS/v1/Basins/hybas_12`), retaining all sub-basins whose centroids or boundaries intersect the catchment corridors, verified dam coordinates, and Copernicus EMS validation AOIs (**Figure 1**, **Table 1**).

- **Maiduguri / Ngadda River Basin, Nigeria (`NGA_MAIDUGURI_2024`):** Encompasses 22 HydroBASINS Level-12 sub-basins covering 2,886.7 km² within the semi-arid Sahelian Lake Chad endorheic basin (12.98°–13.45° E, 11.50°–11.98° N). The low-relief alluvial Ngadda River flows northwest from **Alau Dam** (verified breach midpoint: 13.2791° E, 11.7229° N, extracted directly from `EMSR753_AOI01_GRA_MONIT01_facilitiesL_v1`) through metropolitan Maiduguri (~1.15 million inhabitants; WorldPop 2020). Alau Dam impounds a broad shallow seasonal reservoir (~15–25 km²).
- **Wadi Derna Basin and Derna City, Libya (`LBY_DERNA_2023`):** Encompasses 10 HydroBASINS Level-12 sub-basins covering 1,587.7 km² across the steep karstic Jabal al-Akhdar escarpment draining into the Mediterranean Sea (22.38°–22.74° E, 32.52°–32.82° N; 62,901 inhabitants). Two flood-retention rockfill dams—**Abu Mansour Dam (upper)** at 22.5771° E, 32.6594° N (~13 km upstream) and **Al-Bilad Dam (lower)** at 22.6314° E, 32.7531° N (~1 km upstream of Derna, verified from `EMSR696_AOI01_GRA_PRODUCT_facilitiesA/L_v1`)—guarded the incised wadi terminating at Derna's dense coastal alluvial fan.

| Dimension | Maiduguri, Nigeria (Sep 2024) | Derna, Libya (Sep 2023) |
|---|---|---|
| **Climatic Regime** | Semi-arid Sahel (West African Monsoon) | Semi-arid Mediterranean coast (Medicane) |
| **Watershed Geomorphology** | Low-relief alluvial basin (Ngadda → Lake Chad) | Steep incised karstic canyon (Wadi Derna → Sea) |
| **HydroBASINS L12 Scope** | 22 sub-basins (2,886.7 km²) | 10 sub-basins (1,587.7 km²) |
| **Verified Dam Breach(es)** | Alau Dam (13.2791° E, 11.7229° N) | Abu Mansour (22.5771° E, 32.6594° N) & Al-Bilad (22.6314° E, 32.7531° N) |
| **Cascade Flow Regime** | Single dam breach → prolonged wide lateral inundation | Sequential twin-dam collapse → brief high-velocity surge |
| **EMS Audited Extent & Type** | `EMSR753 MONIT01`: 73.52 km² (**100.0% standing water**) | `EMSR696 AOI01`: 6.24 km² (**96.6% flood trace**, 3.4% water) |
| **EMS Graded Structures** | 1,837 affected built-up polygons | 3,979 graded buildings (3,100 damaged, 876 destroyed) |
| **UNOSAT Independent Vector** | `FL20240902NGA` (5–9 Sep VIIRS pre-breach only) | `FL20230912LBY` Pléiades (4.96 km²; 2,217 structures) |

*Table 1. Comparative hydro-geomorphic characteristics and audited independent validation benchmarks for Maiduguri (Nigeria, 2024) and Derna (Libya, 2023).*

### 2.2 Cloud-Native GEE Datasets and Programmatically Audited Validation Vectors

All satellite, elevation, hydrological, land-cover, and exposure layers were accessed natively from the GEE Data Catalog: CHIRPS Daily v2.0 (`UCSB-CHG/CHIRPS/DAILY`, ~5.5 km), GPM IMERG Final v07 (`NASA/GPM_L3/IMERG_V07`, ~11 km, 30-min cadence), Sentinel-1 IW GRD dual-pol VV/VH (`COPERNICUS/S1_GRD`, 10 m), Sentinel-2 SR Harmonized (`COPERNICUS/S2_SR_HARMONIZED`, 10–20 m), Copernicus DEM GLO-30 (`COPERNICUS/DEM/GLO30`, 30 m), MERIT Hydro v1.0.1 (`MERIT/Hydro/v1_0_1`, 90 m), ESA WorldCover v200 (`ESA/WorldCover/v200`, 10 m), JRC Global Surface Water v1.4 (`JRC/GSW1_4/GlobalSurfaceWater`, 30 m), OpenLandMap USDA Soil Texture (`OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02`, 250 m), WorldPop 2020 (`WorldPop/GP/100m/pop`, 100 m), and Google Open Buildings v3 (`GOOGLE/Research/open-buildings/v3/polygons`, confidence ≥ 0.75).

Independent validation shapefiles were retrieved programmatically via the Copernicus EMS Rapid Mapping Dashboard REST API (`EMSR753` initial + `MONIT01`; `EMSR696` AOI01 Derna) and the Humanitarian Data Exchange CKAN API (`FL20230912LBY`, `FL20240902NGA`) with SHA-256 provenance logging (`scripts/download_validation_data.py`). All 107 extracted shapefiles were audited for CRS (`EPSG:4326`), geometry counts, bounding boxes, and attribute distributions (`scripts/prepare_validation_data.py`) prior to GEE asset upload. This automated pre-validation audit surfaced two decisive dataset properties:
1. In Maiduguri, `EMSR753 MONIT01` mapped 73.52 km² (`n = 58` polygons, 100.0% labeled `"Flooded area"`) versus 16.62 km² in the initial `GRA_PRODUCT`, whereas UNOSAT `FL20240902NGA` (`VIIRS_20240905_20240909`) represented coarse 375 m *pre-breach* (5–9 September) antecedent flooding; hence `EMSR753 MONIT01` was selected as the post-breach operational benchmark.
2. In Derna, `EMSR696` (`n = 26` polygons, 6.24 km²) categorized **6.03 km² (96.6%) as `"Flood trace"`** and only **0.21 km² (3.4%) as `"Flooded area"`**, empirically confirming rapid oceanic flood recession and providing a dual validation reference alongside UNOSAT's 13 September 2023 Pléiades flood extent (4.96 km²; 2,217 affected structures).

![Figure 1. Study areas and coupled Catchment Runoff-Flood Conditioning Index (CRFCI, 30 m) across (a) Maiduguri / Ngadda River Basin, Nigeria (22 HydroBASINS L12) and (b) Wadi Derna Basin & Coast, Libya (10 HydroBASINS L12), with verified dam breach locations and Copernicus EMS validation AOIs.](../figures/fig1_study_areas_and_susceptibility.png)

---

## 3. Methodology and Software Architecture

The workflow is implemented as a self-contained, six-stage GEE JavaScript pipeline (`gee/africa_dam_flood_cascades_pipeline.js`, 1,128 lines, zero external `require()` dependencies) paired with five zero-dependency Python scripts (`scripts/`, 2,964 lines) for validation ingestion, schema auditing, statistical visualization, and BigTIFF cartographic rendering.

### 3.1 Stage 1: Hydrometeorological Triggers and Pre-Breach Reservoir Monitoring

Event-window, 1-day peak, 3-day, 7-day, and 30-day cumulative rainfall totals and standardized anomalies ($z$-scores and percentage of normal) were derived from CHIRPS Daily v2.0 relative to same-calendar-window climatologies (2001–2023 for Maiduguri; 2001–2022 for Derna; 1.0 mm standard-deviation floor in arid pixels). Sub-daily peak intensity (maximum 30-min rain rate in mm/hr, 48-hr peak accumulation, and daily basin means/maxima) was computed from GPM IMERG v07 (`precipitation` × 0.5 hr per half-hourly granule).

Pre-breach reservoir swelling and post-breach drawdown were quantified from Sentinel-2 SR Harmonized (`CLOUDY_PIXEL_PERCENTAGE < 60%`), masked via Scene Classification Layer (`SCL`, excluding classes 0, 1, 3, 8, 9, 10, 11) and `QA60` bits, across monthly (2020–2024) and bi-weekly (±6 months around breach) median composites inside verified impoundment polygons (`Alau Reservoir`: 13.220°–13.335° E, 11.635°–11.735° N; `Abu Mansour Wadi`: 22.545°–22.605° E, 32.625°–32.670° N). Water surface area (km²) was evaluated using `MNDWI > 0.0` (capturing turbid margins) and strict open water (`MNDWI > 0.10` and `NDWI > -0.05`), retaining only windows with clear-sky valid coverage ≥ 65–70%.

### 3.2 Stage 2: Catchment Runoff and Flash-Flood Conditioning Index (CRFCI)

A physically bounded 30 m **Catchment Runoff and Flash-Flood Conditioning Index (CRFCI)** was formulated on a fixed `[0, 1]` scale across both watersheds to maintain cross-basin comparability:
1. **Floodplain Elevation (`f_hand`, weight 0.24):** Inverse-normalized MERIT Hydro Height Above Nearest Drainage (`HAND` in `[0, 15 m]`).
2. **Hydro-Geomorphic Convergence & Flow Energy (`f_convergence`, weight 0.18):** Blended Topographic Wetness Index ($\text{TWI} = \ln(a / \tan\beta)$, alluvial ponding) and Stream Power Index ($\text{SPI} = \ln(a \tan\beta + 1)$, erosive canyon surge energy) computed from Copernicus DEM GLO-30 (with explicit native 30 m default projection assigned prior to `ee.Terrain.slope`) and MERIT Hydro upstream drainage area (`upa`).
3. **Downstream Dam-Corridor Proximity (`f_dam_corridor`, weight 0.20):** An O(1) pixelwise hydrologically confined exponential decay combining minimum metric distance $d_{\min}$ from verified dam breach coordinates, an upstream elevation gate ($\mathbf{1}_{z \le z_{\text{dam}} + 5}$), and valley-floor `HAND` confinement:
   $$f_{\text{dam\_corridor}} = \mathbf{1}_{z \le z_{\text{dam}}+5} \cdot \frac{\exp(-d_{\min} / L_{\text{decay}})}{1 + \text{HAND} / 8}$$
   with $L_{\text{decay}} = 18\text{ km}$ (Maiduguri) and $10\text{ km}$ (Derna).
4. **Surface Runoff Potential (`f_runoff_cover`, weight 0.14):** Remapped 10 m ESA WorldCover v200 classes (built-up = 0.95, water = 0.90, bare/sparse = 0.78, cropland = 0.55, grass/shrub = 0.45, trees = 0.25).
5. **Soil Infiltration Impedance (`f_soil_runoff`, weight 0.09):** Remapped OpenLandMap 0 cm USDA soil texture classes (clay = 0.95 to sand = 0.20).
6. **Event Rainfall Trigger (`f_rain_trigger`, weight 0.15):** Normalized Stage 1 CHIRPS anomaly ($z \in [0, 5]$).

Both static (`crfci_static`) and coupled (`crfci_coupled`) indices were classified into four conditioning tiers (Low `< 0.35`, Moderate `0.35–0.55`, High `0.55–0.72`, Very High `≥ 0.72`).

### 3.3 Stage 3: Multi-Sensor Flood, Scour, and Urban Disruption Fusion

Four distinct binary detection layers were computed and fused to isolate sensor-specific performance:
1. **Orbit-Separated Sentinel-1 SAR Open Water (`flood_sar_only`):** Ascending and descending IW GRD passes were processed strictly separately (temporal median pre-event vs. event minimum backscatter in Float32, speckle-filtered once on temporal composites with a 30 m circle median). Open water combined calibrated fixed thresholds ($\Delta\text{VH} \le -2.5\text{ dB}$ & $\text{VH}_{\text{post}} \le -18\text{ dB}$, or $\Delta\text{VV} \le -2.5\text{ dB}$ & $\text{VV}_{\text{post}} \le -14\text{ dB}$) with a bounded-Otsu $\Delta\text{VH}$ threshold clamped to $[-5.5, -1.8]\text{ dB}$, masked for permanent water (JRC GSW occurrence ≥ 80% or seasonality ≥ 10 months), steep slopes ($\ge 15^\circ$), and upland `HAND` ($> 15\text{ m}$ Maiduguri; $> 25\text{ m}$ Derna), followed by 3×3 morphological opening.
2. **SAR Urban Backscatter-Disruption Proxy (`impact_sar_urban`):** Inside low-HAND built-up pixels (WorldCover class 50), standardized absolute backscatter deviation relative to pre-event temporal standard deviation was computed:
   $$Z_{\text{urban}} = \max\!\left(\frac{|\text{VV}_{\text{post}} - \text{VV}_{\text{pre}}|}{\max(\sigma_{\text{VV}}, 0.75)},\;\frac{|\text{VH}_{\text{post}} - \text{VH}_{\text{pre}}|}{\max(\sigma_{\text{VH}}, 0.75)}\right)$$
   flagging urban disruption where $Z_{\text{urban}} \ge 2.5$ and $|\Delta\sigma^0| \ge 2.0\text{ dB}$ (capturing both urban flood double-bounce gain and structural collapse loss).
3. **Sentinel-2 Optical Water (`flood_s2_water`):** Valid-domain pixels with $\Delta\text{MNDWI} \ge 0.20$ and $\text{MNDWI}_{\text{post}} \ge -0.05$ between pre-event median and post-event `MNDWI` quality-mosaic composites.
4. **Sentinel-2 Rapid-Recession Scour, Mud & Urban Surface Change (`impact_s2_scour_mud`):** Strictly gated to the low-HAND valley corridor (`HAND ≤ 10 m` Maiduguri; `≤ 22 m` Derna; slope `< 22°`), integrating vegetation stripping ($\Delta\text{NDVI} \le -0.18$ & $\Delta\text{BSI} \ge 0.08$), fresh mud deposition ($\Delta\text{NDTI} \ge 0.06$ & 6-band Euclidean spectral change $\ge 0.14$), and urban alteration (spectral change $\ge 0.16$ & $\Delta\text{BSI} \ge 0.05$ or $\Delta\text{MNDWI} \ge 0.10$).

The fused **Hybrid Cascade Footprint (`cascade_hybrid_footprint`)** forms the logical union of all four layers alongside a 4-class sensor attribution layer (`cascade_source_code`).

### 3.4 Stages 4–5: Stratified Validation, PCUFZ Zoning, and Exposure Accounting

All four models (`S1_SAR_ONLY`, `S2_WATER_ONLY`, `S1_S2_WATER_UNION`, `HYBRID_CASCADE`) were validated strictly inside the official Copernicus EMS operational mapping AOIs (`EMSR753`, `EMSR696`, and `UNOSAT PHR` for Derna) at 20 m scale, deriving IoU/CSI, F1-score, Precision, Recall (POD), FAR, Overall Accuracy, and Cohen's $\kappa$ across `ALL`, `URBAN` (WorldCover 50), `CROPLAND` (40), and `BARE_WADI_VEG` (10, 20, 30, 60) strata, plus operational damaged-building hit rates across all 1,837 `EMSR753` polygons and 3,979 `EMSR696` points (exact and 30 m buffer). Stage 5 combined `crfci_coupled` and `cascade_hybrid_footprint` into a four-class **Potential Cascading Urban Flood Hazard Zone (`PCUFZ`)** raster and aggregated WorldPop 2020 population, WorldCover affected hectares, and Google Open Buildings v3 counts/areas per HydroBASINS Level-12 sub-basin.

### 3.5 Cloud-Computing Architecture, Algorithmic Optimization, and Software Design

Running multi-sensor hazard detection, stratified validation, and continental-scale building exposure cleanly inside GEE's distributed tile engine required four targeted computational optimizations that generalize directly to other Earth observation cloud workflows:

1. **Eliminating Tiled Shortest-Path Bottlenecks (O(1) Pixelwise Routing):** Initial prototypes using GEE's `ee.Image.cumulativeCost(maxDistance = 50000)` for dam-corridor proximity stalled for >2 hours during 30 m GeoTIFF exports because GEE's distributed tile scheduler re-evaluates Dijkstra's solver from scratch across a +50 km halo (`100 × 100 km`) for every 256×256 output tile. Replacing `cumulativeCost` with the analytical `ee.Image.pixelLonLat()` geodesic distance gated by elevation and `HAND` valley confinement (Section 3.2) reduced per-tile complexity to O(1) pixelwise arithmetic with zero neighborhood halo, cutting 30 m `CRFCI` and `PCUFZ` export times from >2 hours (timeout) to ~1–2 minutes (>100× speedup).
2. **Single-Pass Multi-Band Stratified Validation:** Evaluating 4 detectors × 4 land-cover strata (+ 4 UNOSAT benchmarks in Derna) via iterative `reduceRegion()` calls triggered GEE's `Too many concurrent aggregations` runtime ceiling. Stacking all 64–80 confusion-matrix area bands (`tp`, `fp`, `fn`, `tn` per model × stratum) into a single multi-band Float32 image collapsed 16–20 concurrent reductions per site into **one single-pass `reduceRegion()` call**, eliminating concurrency failures and accelerating interactive validation ~10×.
3. **Composite-First SAR Filtering & Spatially Indexed Exposure:** Moving the 30 m speckle median filter from per-scene Sentinel-1 mapping (~15–25 scenes) to the temporal composite reduced spatial convolution cost ~15×; substituting 3×3 morphological opening (`focal_min`/`focal_max`) for `connectedPixelCount(16)` sped up interactive tile rendering ~10×; and evaluating Google Open Buildings v3 (`396,584` polygons in Maiduguri) via per-sub-basin `filterBounds(basinGeom)` leveraged GEE's R-tree spatial index instead of loading the entire basin's building collection into a single worker's memory.
4. **Zero-Dependency Local Geospatial Software Stack:** To guarantee long-term portability across Linux/WSL environments without fragile GDAL/conda dependency conflicts, all local Python tools (`scripts/`) rely solely on the Python 3 standard library plus native OS shared libraries via `ctypes`: binary ESRI Shapefile/DBF parsing with analytical WGS84 Transverse Mercator inverse projection (`prepare_validation_data.py`), direct BigTIFF LZW tile decoding via `libtiff.so.6` (`render_spatial_maps.py`), and crisp 300-DPI vector-over-raster SVG/PNG rendering via `librsvg-2` and `libcairo` (`generate_figures.py`, `render_spatial_maps.py`).

---

## 4. Results

### 4.1 Divergent Rainfall Triggers and Pre-Breach Reservoir Dynamics (Stage 1)

Stage 1 diagnostics reveal starkly contrasting hydrometeorological and storage pathways preceding the two dam failures (**Figure 2**, **Table 2**):

- **Maiduguri (Monsoonal Preconditioning + Sustained Reservoir Storage):** Across the 22 Ngadda sub-basins, CHIRPS recorded sustained monsoonal buildup averaging **251.6 mm over the 30 days ending 10 September 2024** (`max = 275.5 mm`, $z = +1.14$ to $+1.33$), including **91.0 mm during the 1–14 September event window** (**144% of the 2001–2023 climatological mean**; $z = +1.20$, `max = +1.54`). GPM IMERG v07 closely corroborated event magnitude (77.3 mm mean, 104.0 mm max), peaking on 2 September 2024 (26.4 mm mean; peak 30-min rate **15.4 mm/hr**). Multi-year Sentinel-2 MNDWI monitoring (2020–2024) confirmed Alau Reservoir fluctuating seasonally between ~12–25 km² and swelling near capacity (**19.82 km²** in July 2024) prior to the 10 September breach, followed by a sharp **post-breach drawdown to 12.47 km²** in late October–early November 2024 (**−37% surface-area loss**).
- **Derna (Sub-Daily Medicane Cloudburst + Ephemeral Impoundment):** Conversely, Wadi Derna experienced negligible antecedent moisture and a **completely dry Abu Mansour impoundment (`0.000 km²` across all 12 pre-event bi-weekly Sentinel-2 windows)**. On 10 September 2023, GPM IMERG v07 captured an extreme convective cloudburst averaging **90.6 mm across the basin in 24 hours**, peaking at **173.8 mm/day** and **61.6 mm/hr** (**4.0× Maiduguri's peak rain rate**), yielding a 9–12 September storm total of **116.0 mm mean (`max = 154.1 mm`)**. Only **0.059 km²** of transient post-storm ponding appeared in the upper impoundment before drying back to `0.000 km²` in October.
- **Rainfall Product Discrepancy:** While CHIRPS Daily tracked Maiduguri's Sahelian monsoon reliably (91.0 mm vs. IMERG 77.3 mm), **CHIRPS severely missed Storm Daniel over coastal Cyrenaica**, recording just **1.4 mm mean (`max = 3.4 mm`)** versus IMERG's **116.0 mm mean**—an ~83× underestimation attributable to sparse real-time gauge assimilation and infrared cold-cloud-duration biases in warm-core Mediterranean medicanes.

| Hydrometeorological / Reservoir Metric | Maiduguri (Nigeria, 2024) | Derna (Libya, 2023) |
|---|---|---|
| CHIRPS Event Rainfall Mean / Max (mm) | 91.0 / 100.6 (144% normal) | 1.4 / 3.4 *(medicane omission)* |
| CHIRPS 30-Day Antecedent Mean (mm) / $z$ | 251.6 / +1.14 (max +1.33) | 1.4 / +1.41 |
| GPM IMERG v07 Event Mean / Max (mm) | 77.3 / 104.0 | **116.0 / 154.1** |
| IMERG Peak Day Mean / Max (mm) | 26.4 / 34.9 (2 Sep 2024) | **90.6 / 173.8 (10 Sep 2023)** |
| IMERG Peak 30-Min Rain Rate (mm/hr) | 15.4 | **61.6 (4.0× Maiduguri)** |
| Pre-Breach Reservoir Area (S2 MNDWI > 0) | 19.82 km² (Jul 2024; near capacity) | 0.000 km² (dry ephemeral wadi) |
| Post-Breach Reservoir Area (S2 MNDWI > 0) | 12.47 km² (Oct–Nov; −37% drawdown) | 0.059 km² transient → 0.000 km² |

*Table 2. Stage 1 hydrometeorological trigger statistics (CHIRPS Daily v2.0 vs. GPM IMERG v07) and Sentinel-2 MNDWI pre/post-breach reservoir surface areas.*

![Figure 2. Stage 1 hydrometeorological triggers and reservoir dynamics: (a) Maiduguri daily CHIRPS/IMERG and cumulative rainfall; (b) Derna Storm Daniel IMERG cloudburst vs. CHIRPS underestimation; (c) Alau Reservoir 2020–2024 monthly S2 MNDWI time series showing post-breach drawdown; (d) bi-weekly impoundment contrast relative to breach day.](../figures/fig2_rainfall_and_reservoir_dynamics.png)

### 4.2 Stratified Multi-Sensor Detection Performance (Stages 3 & 4)

Independent validation against Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) quantitatively exposes both the **urban SAR double-bounce blind spot** in Maiduguri and the **rapid-recession ceiling** in Derna (**Figure 3**, **Figure 4**, **Table 3**).

#### Maiduguri (`EMSR753 MONIT01`, 73.52 km² standing floodwater)
- **Single-Sensor SAR Collapse in Urban Areas:** Overall, `S1_SAR_ONLY` yielded high precision (0.946; FAR = 0.054) but low recall (25.8%; IoU = 0.254, F1 = 0.405, $\kappa = 0.281$). Land-cover stratification isolates the failure: whereas SAR performed moderately over cropland (F1 = 0.509) and bare/vegetated floodplains (F1 = 0.564), **urban detection collapsed to F1 = 0.033 (IoU = 0.017, Recall = 1.7%)**, mapping just 42.7 ha of the 2,392.7 ha flooded urban core and hitting only **0.6%** of the 1,837 EMS damaged built-up polygons.
- **Breakthrough Gains via Multi-Sensor Hybrid Fusion:** Progressing through `S2_WATER_ONLY` (overall F1 = 0.672, urban F1 = 0.453) and `S1_S2_WATER_UNION` (F1 = 0.698) to the full `HYBRID_CASCADE` detector raised **overall Maiduguri accuracy to F1 = 0.726, IoU = 0.570, Precision = 0.940 (FAR = 0.060), Recall = 59.2%, and $\kappa = 0.602$** (+124% IoU and +79% F1 over SAR-only). **Urban F1 jumped 18-fold from 0.033 to 0.585** (IoU 24× from 0.017 to 0.413; Precision = 0.891), cropland and bare/vegetated strata reached **F1 = 0.789 and 0.783**, and the **damaged-building hit rate surged 55-fold to 33.0% exact overlap and 46.1% within 30 m**.

#### Derna (`EMSR696`, 6.24 km² [96.6% flood trace] & `UNOSAT PHR`, 4.97 km²)
- **Rapid-Recession Ceiling:** Because 96.6% of Derna's flood wave drained into the sea before post-event Sentinel acquisitions, `S2_WATER_ONLY` mapped only 13.9 ha (Recall = 1.8%, F1 = 0.035 vs. EMS; F1 = 0.014 vs. UNOSAT PHR). `S1_SAR_ONLY` reached F1 = 0.259 (IoU = 0.149, Precision = 0.400, Recall = 19.2%) against EMS and F1 = 0.202 (IoU = 0.112) against UNOSAT Pléiades, with high false alarms (FAR = 0.600) from karstic surface wetting.
- **Consistent Hybrid Gains Across Both Independent Benchmarks:** Fusing Sentinel-2 scour/mud and SAR urban disruption (`HYBRID_CASCADE`) improved **both precision and recall** across every stratum and benchmark: Copernicus EMS **IoU increased +42% (0.149 → 0.211), F1 +34% (0.259 → 0.348), Precision (0.400 → 0.476), and $\kappa$ (0.203 → 0.291)**, reaching **F1 = 0.405 in wadi/bare corridors and F1 = 0.410 in cropland**. Against UNOSAT Pléiades, Hybrid fusion boosted **IoU by +61% (0.112 → 0.180), F1 by +51% (0.202 → 0.305), and $\kappa$ by +71% (0.146 → 0.250)**, lifting capture of Derna's 3,979 EMS-graded structures from 12.2% (SAR) to **15.9% exact and 31.2% within 30 m**.

| Site & Benchmark | Stratum | Model | IoU (CSI) | F1-Score | Precision | Recall (POD) | FAR | Cohen's $\kappa$ |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **Maiduguri (`EMSR753`)** | ALL (7,349 ha) | `S1_SAR_ONLY` | 0.254 | 0.405 | 0.946 | 0.258 | 0.054 | 0.281 |
| | | `S2_WATER_ONLY` | 0.506 | 0.672 | 0.969 | 0.515 | 0.031 | 0.545 |
| | | `S1_S2_WATER_UNION` | 0.536 | 0.698 | 0.962 | 0.547 | 0.038 | 0.573 |
| | | **`HYBRID_CASCADE`** | **0.570** | **0.726** | **0.940** | **0.592** | **0.060** | **0.602** |
| **Maiduguri (`EMSR753`)** | URBAN (2,393 ha) | `S1_SAR_ONLY` | 0.017 | 0.033 | 0.949 | 0.017 | 0.051 | 0.022 |
| | | **`HYBRID_CASCADE`** | **0.413** | **0.585** | **0.891** | **0.435** | **0.109** | **0.472** |
| **Maiduguri (`EMSR753`)** | CROPLAND (2,753 ha) | `S1_SAR_ONLY` | 0.341 | 0.509 | 0.965 | 0.346 | 0.035 | 0.362 |
| | | **`HYBRID_CASCADE`** | **0.652** | **0.789** | **0.970** | **0.665** | **0.030** | **0.673** |
| **Maiduguri (`EMSR753`)** | BARE/VEG (2,176 ha) | `S1_SAR_ONLY` | 0.393 | 0.564 | 0.935 | 0.404 | 0.065 | 0.386 |
| | | **`HYBRID_CASCADE`** | **0.643** | **0.783** | **0.949** | **0.666** | **0.051** | **0.639** |
| **Derna (`EMSR696`)** | ALL (624 ha) | `S1_SAR_ONLY` | 0.149 | 0.259 | 0.400 | 0.192 | 0.600 | 0.203 |
| | | `S2_WATER_ONLY` | 0.018 | 0.035 | 0.810 | 0.018 | 0.190 | 0.031 |
| | | **`HYBRID_CASCADE`** | **0.211** | **0.348** | **0.476** | **0.274** | **0.524** | **0.291** |
| **Derna (`EMSR696`)** | URBAN (284 ha) | `S1_SAR_ONLY` | 0.111 | 0.199 | 0.519 | 0.123 | 0.481 | 0.129 |
| | | **`HYBRID_CASCADE`** | **0.149** | **0.260** | **0.586** | **0.167** | **0.414** | **0.184** |
| **Derna (`EMSR696`)** | BARE/WADI (326 ha) | `S1_SAR_ONLY` | 0.179 | 0.304 | 0.374 | 0.257 | 0.626 | 0.252 |
| | | **`HYBRID_CASCADE`** | **0.254** | **0.405** | **0.450** | **0.368** | **0.550** | **0.355** |
| **Derna (`UNOSAT PHR`)** | ALL (497 ha) | `S1_SAR_ONLY` | 0.112 | 0.202 | 0.269 | 0.162 | 0.731 | 0.146 |
| | | **`HYBRID_CASCADE`** | **0.180** | **0.305** | **0.363** | **0.263** | **0.637** | **0.250** |

*Table 3. Stratified pixel-level validation metrics (20 m) comparing single-sensor SAR, optical water, water union, and the full multi-sensor hybrid cascade detector against independent Copernicus EMS and UNOSAT Pléiades benchmarks.*

![Figure 3. Independent operational validation across Maiduguri (EMSR753) and Derna (EMSR696 & UNOSAT PHR): (a–b) F1-score (bars) and IoU/CSI (white circles) stratified by land cover; (c) operational damaged-building hit rates comparing S1 SAR-only vs. Hybrid Cascade (exact and 30 m buffer).](../figures/fig3_multisensor_validation_comparison.png)

![Figure 4. High-resolution (20 m) multi-sensor flood and cascade attribution maps zoomed onto operational mapping corridors: (a) Alau Dam to central Maiduguri overlaid with EMSR753 flood polygons; (b) Abu Mansour and Al-Bilad dams to coastal Derna overlaid with EMSR696 and UNOSAT Pléiades outlines.](../figures/fig4_multisensor_cascade_maps.png)

### 4.3 Sub-Basin Cascading Hazard Hotspots and Human/Asset Exposure (Stages 2 & 5)

Coupling `CRFCI` with multi-sensor footprints (`PCUFZ`, **Figure 5**) exposes sharp spatial concentration and severe exposure underestimation under single-sensor SAR (**Figure 6**, **Table 4**):

- **Maiduguri Hotspot Concentration & Exposure Underestimation:** Across the 22 Ngadda sub-basins (1,150,207 residents; 396,584 Google Open Buildings v3 structures), the hybrid cascade footprint spanned 216.75 km² (1,511.7 ha urban built-up; 9,062.0 ha cropland), co-locating with **274,091 exposed residents** (15,764 in PCUFZ Class 4) and **46,622 exposed buildings** (273.3 ha roof footprint; 3,694 in PCUFZ Class 4). In contrast, `S1_SAR_ONLY` estimated just 41,651 exposed residents and 1,199 exposed buildings—**underestimating human exposure by 6.6× and building exposure by 38.9×**. Two contiguous Ngadda sub-basins downstream of Alau Dam—`HYBAS_ID 1121927710` (central Maiduguri; 140.1 km², `CRFCI = 0.532`, `f_dam = 0.369`, **193,304 exposed residents**, **33,373 exposed buildings**, 1,192.0 ha urban flooded) and `HYBAS_ID 1120740150` (downstream peri-urban Ngadda; 133.9 km², `CRFCI = 0.507`, 68.36 km² impacted, **46,287 exposed residents**, **6,575 exposed buildings**)—concentrate **87.4% of all exposed residents (239,591)** and **85.7% of all exposed buildings (39,948)**.
- **Derna Corridor Focusing, Plateau Wetting Artifacts & Data Coverage Gap:** Across Derna's 10 sub-basins (62,901 residents), highest dam-corridor conditioning (`f_dam = 0.045–0.075`) and urban impact (`17.0 ha` in `1120033270`) focused tightly along Wadi Derna (`2,723` WorldPop exposed residents; `107` in PCUFZ Class 4). Outside Wadi Derna, three flat southern interior arid sub-basins (`1121674460`, `1121674940`, `1121675470`, `f_dam = 0.000`) exhibited 295.6 km² of SAR wetting drops over rain-moistened desert surfaces, illustrating why dam-corridor susceptibility coupling (`CRFCI` / `PCUFZ`) separates true dam-cascade corridors from interior desert wetting artifacts. Querying Google Open Buildings v3 across all 10 Derna sub-basins returned **0 footprints** because Libya lies outside the dataset's geographic coverage mask; structural exposure in Derna is anchored directly to the audited operational inventories (**3,979 Copernicus EMS graded buildings**, including **876 destroyed**, and **2,217 UNOSAT Pléiades affected structures**).

| Priority Sub-Basin (`HYBAS_ID`) | Site & Role | Area (km²) | Mean CRFCI | `f_dam` | Hybrid Impact (km²) | Urban Impact (ha) | Exposed Pop. (Hybrid / SAR) | Exposed Bldgs (Hybrid / SAR) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `1121927710` | Maiduguri #1 (Urban Core) | 140.1 | 0.532 | 0.369 | 37.23 | 1,192.0 | 193,304 / 23,040 | 33,373 / 590 |
| `1120740150` | Maiduguri #2 (Downstream) | 133.9 | 0.507 | 0.275 | 68.36 | 161.4 | 46,287 / 12,188 | 6,575 / 470 |
| `1120743680` | Maiduguri #3 (West Urban) | 16.4 | 0.480 | 0.210 | 1.67 | 59.9 | 11,671 / 252 | 2,807 / 10 |
| `1120745070` | Maiduguri #4 (Alau Reach) | 125.5 | 0.522 | 0.515 | 10.75 | 0.5 | 6,846 / 1,920 | 88 / 3 |
| `1120739290` | Maiduguri #5 (NE Outflow) | 10.7 | 0.508 | 0.204 | 7.06 | 0.0 | 4,759 / 1,508 | 0 / 0 |
| **All 22 Sub-Basins** | **Maiduguri Basin Total** | **2,886.7** | **0.491** | **—** | **216.75** | **1,511.7** | **274,091 / 41,651** | **46,622 / 1,199** |
| `1120033270` | Derna Coastal Urban Fan | 138.4 | 0.263 | 0.045 | 28.85 | 17.0 | 349 / 302 | *0 (OBv3 gap)* |
| `1120033280` | Wadi Derna Dam Reach | 75.3 | 0.242 | 0.075 | 5.10 | 3.1 | 83 / 71 | *0 (OBv3 gap)* |
| `1120033260` | Lower Wadi / East Derna | 92.4 | 0.325 | 0.067 | 10.58 | 1.7 | 80 / 69 | *0 (OBv3 gap)* |
| **All 10 Sub-Basins** | **Derna Basin Total** | **1,587.7** | **0.285** | **—** | **420.48*** | **29.4** | **2,723 / 2,392** | *EMS: 3,979 graded* |

*\*Note: Derna basin-wide Hybrid total includes ~295.6 km² of rain-wetted arid plateau SAR anomalies in non-dam interior sub-basins (`f_dam = 0.000`); inside the EMSR696 operational AOI, Hybrid extent is 3.59 km² vs. 6.24 km² EMS reference.*

*Table 4. Priority HydroBASINS Level-12 sub-basin susceptibility, multi-sensor impact, and human/structural exposure summary.*

![Figure 5. Potential Cascading Urban Flood Hazard Zones (PCUFZ, 30 m) across (a) Maiduguri / Ngadda River Basin and (b) Wadi Derna Basin, highlighting top priority HydroBASINS L12 sub-basins and verified dam breach sites.](../figures/fig5_pcufz_hazard_and_hotspots.png)

![Figure 6. Sub-basin hotspot concentration and multi-sensor exposure accounting: (a) Maiduguri top-8 HydroBASINS L12 sub-basins showing 87.4% of exposed residents and 85.7% of exposed buildings concentrated in two Ngadda sub-basins; (b) SAR-only underestimation gap (6.6× population, 38.9× buildings in Maiduguri) and Derna operational structural benchmarks.](../figures/fig6_subbasin_hotspots_and_exposure.png)

---

## 5. Discussion

### 5.1 Implications for Multi-Sensor Geospatial Computing Pipelines

Our comparative benchmarking establishes three concrete design principles for cloud-based hazard informatics across semi-arid Africa. First, the **CHIRPS vs. IMERG divergence in Derna** (1.4 mm vs. 116.0 mm mean; 173.8 mm/day max) proves that automated early-warning pipelines cannot rely solely on infrared cold-cloud-duration rainfall datasets when monitoring Mediterranean or transitional arid zones; fusing long-term CHIRPS saturation anomalies with sub-daily microwave GPM IMERG v07 is essential. Second, **Sentinel-2 MNDWI reservoir tracking** excels for perennial/seasonal reservoirs such as Alau Dam (capturing 19.8 km² near-capacity pre-breach persistence and −37% post-breach drawdown) but yields zero lead time in dry ephemeral detention wadis like Abu Mansour, where sub-daily rainfall-runoff nowcasting and in-situ telemetry remain irreplaceable.

Third, the **18-fold urban F1 improvement in Maiduguri** (`0.033 → 0.585`) and **55-fold gain in exact damaged-building hit rate** (`0.6% → 33.0%`) quantify the severe downstream error introduced by single-sensor C-band SAR open-water mapping in African cities, where SAR-only footprints miss >97% of exposed structures and >84% of exposed residents. In rapid-recession Derna (96.6% receded flood trace), augmenting SAR with low-HAND optical scour, turbidity, and urban backscatter-disruption proxies consistently boosted IoU by +42% to +61% across both Copernicus EMS and UNOSAT benchmarks, while illustrating an inherent physical ceiling (`F1 = 0.348`) for 10–20 m Sentinel imagery that necessitates sub-meter optical change detection or InSAR coherence for building-level rapid flash-flood grading.

### 5.2 Computational Scalability, Open Exposure Gaps, and Limitations

From a geoscientific software engineering perspective, replacing tiled `cumulativeCost` with O(1) pixelwise valley-confined routing and collapsing stratified validation into a single-pass multi-band reduction proved decisive in making a complete six-stage GEE pipeline run reliably within interactive and batch cloud quotas. Four transparent limitations remain: (1) **Non-causality:** Spatial overlap in PCUFZ zones identifies co-located watershed conditioning and satellite-detected cascade footprints rather than structural failure causation. (2) **Arid Soil-Wetting SAR False Alarms:** Post-storm desert wetting across flat non-dam interior plateaus (~296 km² in Derna) mimics shallow water in C-band GRD amplitude; pairing detections with `f_dam_corridor` and `HAND` mitigates but does not eliminate plateau anomalies outside canyon valleys. (3) **Open Exposure Data Boundaries:** Google Open Buildings v3 enabled rapid sub-basin accounting across 396,584 structures in Maiduguri yet returned zero features in Libya; Pan-African risk platforms should combine Google Open Buildings with Microsoft Global ML Building Footprints or OpenStreetMap across North Africa. (4) **Demographic Lag:** WorldPop 2020 predates 2023–2024 urban expansion and IDP camp growth in Maiduguri, making our 274,091 exposed-population estimate conservative relative to humanitarian displacement reports (>400,000 residents). Because the entire MIT-licensed workflow executes from a single GEE file using public datasets, it is immediately transferable to emerging African dam-cascade events (e.g., Mokwa, Niger State, Nigeria, May 2025).

---

## 6. Conclusions

We designed, computationally optimized, and independently validated an open-source, six-stage Google Earth Engine framework and zero-dependency Python geospatial suite for extreme-rainfall and dam-failure cascading urban flood hazards in semi-arid Africa, comparing Maiduguri (Nigeria, 2024) and Derna (Libya, 2023). Four primary conclusions emerge:

1. **Algorithmic Cloud Optimization:** Replacing 50 km tiled `cumulativeCost` routing with O(1) pixelwise valley-confined dam-corridor proximity (>100× speedup) and collapsing 16–20 stratified validation reductions into a single multi-band pass eliminates GEE timeout and concurrent-aggregation failures at 20–30 m resolution.
2. **Contrasting Triggers & Product Biases:** Maiduguri followed prolonged monsoonal saturation (251.6 mm 30-day rainfall; Alau Reservoir at 19.8 km² before a 37% post-breach drawdown), whereas Derna followed an extreme sub-daily medicane cloudburst (GPM IMERG 173.8 mm/day, 61.6 mm/hr) over a dry wadi that CHIRPS Daily missed almost entirely (1.4 mm).
3. **Multi-Sensor Fusion Closes the Urban SAR Gap:** Standard Sentinel-1 SAR missed 98.3% of flooded urban area in Maiduguri (urban F1 = 0.033; 0.6% damaged-building hit rate), underestimating exposed population by 6.6× and exposed buildings by 38.9×. Multi-sensor hybrid fusion elevated Maiduguri overall accuracy to F1 = 0.726 (IoU = 0.570, Precision = 0.940), increased urban F1 18-fold (0.585), and lifted damaged-building capture 55-fold (33.0% exact; 46.1% within 30 m), while improving rapid-recession Derna IoU by +42% (EMS) and +61% (UNOSAT Pléiades).
4. **Hyper-Localized Sub-Basin Prioritization:** Two contiguous HydroBASINS Level-12 sub-basins downstream of Alau Dam concentrate 87.4% of Maiduguri's exposed population (239,591) and 85.7% of exposed buildings (39,948), offering precise spatial targets for dam-safety retrofits and resilient urban planning.

---

## Computer Code Availability

- **Name of code:** `africa-dam-flood-cascades-gee`
- **Developer and contact:** Abdulrazak Yahuza, Department of Computer Science, Kaduna Polytechnic, Kaduna, Nigeria (`yahuzaabdulrazak@gmail.com`)
- **Year first available:** 2026
- **Hardware requirements:** Standard desktop or laptop with internet access (all satellite processing runs server-side on Google Earth Engine; local validation auditing and figure/map rendering require <2 GB RAM)
- **Software requirements:** Google Earth Engine account (browser-based Code Editor) for `gee/africa_dam_flood_cascades_pipeline.js`; Python 3.10+ (standard library only; zero `pip` geospatial packages required, utilizing native `libtiff` and `librsvg`/`libcairo` on Linux for BigTIFF/PNG rendering)
- **Program language:** JavaScript (GEE API) and Python 3
- **Program size:** 4,092 lines (~200 KB total: 1,128 lines / 52 KB GEE JavaScript pipeline + 2,964 lines / 148 KB Python download, auditing, cartographic, and figure utilities)
- **License:** MIT License
- **Public source code repository:** https://github.com/abdullyahuza/africa-dam-flood-cascades-gee

## Data Availability

All primary satellite, terrain, hydrological, and exposure datasets are publicly accessible through the Google Earth Engine Data Catalog. Independent operational validation shapefiles are publicly available from Copernicus Emergency Management Service (`EMSR753` and `EMSR696`, https://mapping.emergency.copernicus.eu/) and UNITAR-UNOSAT via the Humanitarian Data Exchange (`FL20230912LBY` and `FL20240902NGA`, https://data.humdata.org/). All exported summary CSV tables, validation audit reports, and high-resolution figures are archived directly in the GitHub repository (https://github.com/abdullyahuza/africa-dam-flood-cascades-gee).

## CRediT Authorship Contribution Statement

**Abdulrazak Yahuza:** Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Writing – original draft, Writing – review & editing, Visualization.

## Declaration of Competing Interest

The author declares that he has no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

---

## References

- Boulange, J., Hanasaki, N., Yamazaki, D., & Pokhrel, Y. (2021). Role of dams in reducing global flood exposure under climate change. *Nature Communications*, 12(1), 417. https://doi.org/10.1038/s41467-020-20704-0
- Chini, M., Pelich, R., Pulvirenti, L., Pierdicca, N., Hostache, R., & Matgen, P. (2019). Sentinel-1 InSAR coherence to detect floodwater in urban areas: Houston and Hurricane Harvey as a test case. *Remote Sensing*, 11(2), 107. https://doi.org/10.3390/rs11020107
- Copernicus EMS. (2023). *EMSR696: Flood in Libya — AOI01 Derna Grading Product*. European Commission, Joint Research Centre. https://mapping.emergency.copernicus.eu/activations/EMSR696
- Copernicus EMS. (2024). *EMSR753: Flood in Borno, Nigeria — AOI01 Maiduguri Grading Monitoring 01*. European Commission, Joint Research Centre. https://mapping.emergency.copernicus.eu/activations/EMSR753
- DeVries, B., Huang, C., Armston, J., Huang, W., Jones, J. W., & Lang, M. W. (2020). Rapid and robust monitoring of flood events using Sentinel-1 and Landsat data on the Google Earth Engine. *Remote Sensing of Environment*, 240, 111664. https://doi.org/10.1016/j.rse.2020.111664
- Fluixá-Sanmartín, J., Altarejos-García, L., Morales-Torres, A., & Escuder-Bueno, I. (2018). Review article: Climate change impacts on dam safety. *Natural Hazards and Earth System Sciences*, 18(9), 2471–2488. https://doi.org/10.5194/nhess-18-2471-2018
- Funk, C., Peterson, P., Landsfeld, M., Pedreros, D., Verdin, J., Shukla, S., Husak, G., Rowland, J., Harrison, L., Hoell, A., & Michaelsen, J. (2015). The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. *Scientific Data*, 2, 150066. https://doi.org/10.1038/sdata.2015.66
- Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., & Moore, R. (2017). Google Earth Engine: Planetary-scale geospatial analysis for everyone. *Remote Sensing of Environment*, 202, 18–27. https://doi.org/10.1016/j.rse.2017.06.031
- Huffman, G. J., Stocker, E. F., Bolvin, D. T., Nelkin, E. J., & Tan, J. (2023). *GPM IMERG Final Precipitation L3 Half Hourly 0.1 degree x 0.1 degree V07*. Goddard Earth Sciences Data and Information Services Center (GES DISC).
- IPCC. (2021). *Climate Change 2021: The Physical Science Basis. Contribution of Working Group I to the Sixth Assessment Report*. Cambridge University Press.
- Lehner, B., & Grill, G. (2013). Global river hydrography and network routing: Baseline data and new approaches to study the world's large river systems. *Hydrological Processes*, 27(15), 2171–2186. https://doi.org/10.1002/hyp.9740
- Mason, D. C., Giustarini, L., Garcia-Pintado, J., & Cloke, H. L. (2014). Detection of flooded urban areas in high resolution Synthetic Aperture Radar images using double scattering. *International Journal of Applied Earth Observation and Geoinformation*, 28, 150–159. https://doi.org/10.1016/j.jag.2013.12.002
- OCHA. (2024). *Nigeria: Borno State Floods Flash Update (September 2024)*. United Nations Office for the Coordination of Humanitarian Affairs.
- Pekel, J.-F., Cottam, A., Gorelick, N., & Belward, A. S. (2016). High-resolution mapping of global surface water and its long-term changes. *Nature*, 540(7633), 418–422. https://doi.org/10.1038/nature20584
- Sirko, W., Kashubin, S., Ritter, M., Annkah, A., Bouchareb, Y. S. E., Dauphin, Y., Keysers, D., Neumann, M., Cisse, M., & Quinn, J. (2021). Continental-scale building detection from high resolution satellite imagery. *arXiv preprint arXiv:2107.12283*.
- Tatem, A. J. (2017). WorldPop, open data for spatial demography. *Scientific Data*, 4, 170004. https://doi.org/10.1038/sdata.2017.4
- Tellman, B., Sullivan, J. A., Kuhn, C., Kettner, A. J., Doyle, C. S., Brakenridge, G. R., Erickson, T. A., & Slayback, D. A. (2021). Satellite imaging reveals increased proportion of population exposed to floods. *Nature*, 596(7870), 80–86. https://doi.org/10.1038/s41586-021-03695-w
- Twele, A., Cao, W., Plank, S., & Martinis, S. (2016). Sentinel-1-based flood mapping: A fully automated processing chain. *International Journal of Remote Sensing*, 37(13), 2990–3004. https://doi.org/10.1080/01431161.2016.1192304
- UNOSAT. (2023). *FL20230912LBY: Flood Impact Assessment in Derna City, City Centre, and Derna Dams, Libya*. UNITAR-UNOSAT / Humanitarian Data Exchange.
- Xu, H. (2006). Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery. *International Journal of Remote Sensing*, 27(14), 3025–3033. https://doi.org/10.1080/01431160600589179
- Yamazaki, D., Ikeshima, D., Sosa, J., Bates, P. D., Allen, G. H., & Pavelsky, T. M. (2019). MERIT Hydro: A high-resolution global hydrography map based on latest topography dataset. *Water Resources Research*, 55(6), 5053–5073. https://doi.org/10.1029/2019WR024873
- Zachariah, M., et al. (2023). *Interplay of climate change-exacerbated rainfall, exposure and vulnerability led to widespread impacts in the Mediterranean region*. World Weather Attribution.
- Zanaga, D., Van De Kerchove, R., Daems, D., De Keersmaecker, W., Brockmann, C., Kirches, G., Wevers, J., Cartus, O., Santoro, M., Fritz, S., Lesiv, M., Herold, M., Tsendbazar, N.-E., Xu, P., Ramoino, F., & Arino, O. (2022). *ESA WorldCover 10 m 2021 v200*. Zenodo. https://doi.org/10.5281/zenodo.7254221
- Zscheischler, J., Westra, S., van den Hurk, B. J. J. M., Seneviratne, S. I., Ward, P. J., Pitman, A., AghaKouchak, A., Bresch, D. N., Leonard, M., Wahl, T., & Zhang, X. (2018). Future climate risk from compound events. *Nature Climate Change*, 8(6), 469–477. https://doi.org/10.1038/s41558-018-0156-3
