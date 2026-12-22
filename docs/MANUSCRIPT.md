# A Cloud-Native Multi-Sensor Computing Framework for Extreme-Rainfall and Dam-Failure Cascading Urban Flood Hazards in Semi-Arid Africa

**Abdulrazak Yahuza\***

*Department of Computer Science, Kaduna Polytechnic, Kaduna, Nigeria*  
\*Corresponding author. E-mail: yahuzaabdulrazak@gmail.com | ORCID: [Insert ORCID iD]

---

## Abstract

Compound flood disasters driven by extreme rainfall and dam failures pose severe risks to semi-arid African cities, yet automated Earth observation workflows often struggle in dense urban settings and fast-draining catchments. Single-sensor synthetic aperture radar (SAR) amplitude thresholding is frequently degraded by urban double-bounce scattering, while rapid flood recession leaves little standing water by the time satellites pass overhead. In addition, high-resolution cloud workflows in Google Earth Engine (GEE) commonly encounter tiled memory timeouts and concurrent-aggregation limits. This paper presents an open-source, six-stage GEE pipeline paired with a zero-dependency Python validation and mapping toolkit, evaluated on two contrasting dam-failure floods: the 10 September 2024 Alau Dam breach in Maiduguri, Nigeria (22 HydroBASINS Level-12 sub-basins, 2,886.7 km²) and the 10–11 September 2023 Storm Daniel twin-dam collapse in Derna, Libya (10 sub-basins, 1,587.7 km²). To maintain computational scalability at 20–30 m resolution, we replace tiled `cumulativeCost` routing with an O(1) pixelwise valley-confined proximity formulation and consolidate stratified validation into a single multi-band reduction. Against independent Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) vectors, single-sensor Sentinel-1 SAR achieved an urban F1-score of only 0.033 (1.7% recall; 0.6% damaged-building hit rate) in Maiduguri, underestimating exposed residents by 6.6× and exposed Google Open Buildings v3 structures by 38.9×. Fusing orbit-separated SAR urban-disruption metrics with Sentinel-2 water, turbidity, and scour indices increased Maiduguri's overall F1 to 0.726 (IoU = 0.570, Precision = 0.940), urban F1 to 0.585, and damaged-building capture to 33.0% (46.1% within 30 m). In Derna, where 96.6% of the reference extent consisted of receded flood traces, hybrid fusion improved IoU by 42% against Copernicus EMS (F1 = 0.348) and by 61% against UNOSAT Pléiades (F1 = 0.305). Rainfall diagnostics also reveal an ~83× CHIRPS Daily underestimation of Storm Daniel relative to GPM IMERG v07 (1.4 vs. 116.0 mm mean), while exposure accounting shows that two Ngadda sub-basins contain 87.4% of Maiduguri's exposed population and that Libya lacks Google Open Buildings v3 coverage. All source code is publicly available on GitHub under the MIT License.

**Keywords:** Geospatial cloud computing; Google Earth Engine; Multi-sensor fusion; Cascading flood hazards; Dam failure; Sentinel-1 SAR; Sentinel-2; HydroBASINS

---

## 1. Introduction

Flood hazards in semi-arid Africa are increasingly shaped by compound interactions between intense rainfall anomalies, aging water-retention structures, and rapid settlement expansion onto riverine floodplains and ephemeral wadis (Zscheischler et al., 2018; IPCC, 2021; Tellman et al., 2021). When extreme precipitation coincides with structural spillway or embankment failure, stored water is released abruptly into downstream urban corridors, generating flood waves that behave very differently from gradual fluvial inundation (Fluixá-Sanmartín et al., 2018; Boulange et al., 2021). Two major events separated by one year illustrate the range of physical conditions and remote-sensing difficulties involved in such cascades. On 10 September 2024, following sustained West African Monsoon rainfall across the Ngadda River catchment, a breach at the Alau Dam roughly 20 km southeast of Maiduguri (Borno State, Nigeria) inundated large portions of the city, affecting residential areas, markets, schools, hospitals, and displacement camps (Copernicus EMS, 2024; OCHA, 2024). Exactly one year earlier, on 10–11 September 2023, Mediterranean Storm Daniel dropped heavy convective rain across the steep karstic Wadi Derna watershed in northeastern Libya, leading to the sequential collapse of the Abu Mansour and Al-Bilad dams and sending a debris-laden flood wave through central Derna into the Mediterranean Sea (Copernicus EMS, 2023; UNOSAT, 2023; Zachariah et al., 2023).

Cloud geospatial platforms such as Google Earth Engine (GEE) allow researchers and public agencies to process multi-sensor satellite archives rapidly without local cluster hardware or commercial GIS software (Gorelick et al., 2017; DeVries et al., 2020). Even so, building a single GEE workflow that transfers reliably across contrasting semi-arid flood regimes raises several practical software and remote-sensing issues. First, operational hazard monitoring in Africa frequently relies on infrared-calibrated daily rainfall products such as CHIRPS Daily (Funk et al., 2015). How CHIRPS compares with sub-daily multi-satellite microwave retrievals such as GPM IMERG v07 (Huffman et al., 2023) during coastal Mediterranean cyclones versus Sahelian monsoon events, and how well optical Sentinel-2 water indices (Xu, 2006) track pre-breach reservoir storage in perennial versus ephemeral basins, remains under-tested in comparative dam-cascade workflows.

Second, single-sensor flood mapping behaves very differently depending on land cover and drainage geometry. Standard C-band Sentinel-1 SAR amplitude-drop methods perform well over open agricultural floodplains (Twele et al., 2016), but they routinely miss floodwater in dense built-up areas because corner reflections between standing water and building walls keep backscatter high (Mason et al., 2014; Chini et al., 2019). In steep coastal canyons like Wadi Derna, an additional problem arises: water drains into the sea within hours, leaving scoured earth, mud, and rubble rather than standing water by the time Sentinel-1 or Sentinel-2 passes overhead. Under those conditions, water-only detectors fail unless supplemented with surface-change, turbidity, and urban backscatter-disruption indicators.

Third, implementing multi-stage hazard modeling, stratified accuracy assessment, and building-level exposure accounting at 20–30 m resolution inside GEE often runs into distributed-execution limits. Tiled shortest-path operations such as `cumulativeCost` can stall for hours when evaluated over wide distance halos, iterative `reduceRegion` loops across multiple models and land-cover strata can trigger GEE's concurrent-aggregation cap, and unindexed vector overlays over hundreds of thousands of building polygons can exceed worker memory. Translating satellite footprints into actionable sub-basin metrics using HydroBASINS (Lehner and Grill, 2013), WorldPop (Tatem, 2017), and Google Open Buildings v3 (Sirko et al., 2021) also requires careful auditing of regional data coverage gaps and exposure bias caused by urban SAR omission.

In this study, we design, optimize, and validate an open-source, six-stage GEE pipeline together with a zero-dependency Python suite for shapefile auditing, BigTIFF decoding, and cartographic rendering. Using Maiduguri (2024) and Derna (2023) as comparative test cases validated against operational Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT (`FL20230912LBY`) crisis maps, we examine three questions: (1) how rainfall triggers (CHIRPS vs. GPM IMERG v07) and pre-breach Sentinel-2 reservoir dynamics differed prior to the Alau and Wadi Derna failures; (2) to what extent orbit-separated SAR urban-disruption and Sentinel-2 water, turbidity, and scour fusion reduces urban and rapid-recession validation errors across land-cover classes; and (3) how strongly coupled hazard zones concentrate human and structural exposure across HydroBASINS Level-12 sub-basins, and by what factor single-sensor SAR underestimates urban exposure. Throughout the analysis, spatial overlap is interpreted strictly in non-causal terms: satellite data quantify co-located meteorological anomalies, reservoir surface changes, watershed conditioning, and flood or damage footprints, whereas engineering causes of dam failure are drawn from published operational assessments.

---

## 2. Study Areas and Data

### 2.1 Comparative Semi-Arid African Catchments

Study boundaries were defined hydrologically using WWF HydroSHEDS HydroBASINS Level-12 (`WWF/HydroSHEDS/v1/Basins/hybas_12`) by selecting all sub-basins intersecting the upstream-to-downstream catchment corridors, verified dam locations, and Copernicus EMS validation boundaries (Fig. 1, Table 1).

The Maiduguri study area (`NGA_MAIDUGURI_2024`) comprises 22 HydroBASINS Level-12 sub-basins totaling 2,886.7 km² in the semi-arid Sahelian Lake Chad endorheic basin (12.98°–13.45° E, 11.50°–11.98° N). The low-relief alluvial Ngadda River drains northwest from Alau Dam (breach midpoint 13.2791° E, 11.7229° N, verified from `EMSR753_AOI01_GRA_MONIT01_facilitiesL_v1`) directly through metropolitan Maiduguri, where WorldPop 2020 estimates 1,150,207 residents across the 22 sub-basins. Alau Dam impounds a broad, shallow seasonal reservoir spanning roughly 15 to 25 km² in surface area.

The Derna study area (`LBY_DERNA_2023`) covers 10 HydroBASINS Level-12 sub-basins totaling 1,587.7 km² across the steep karstic Jabal al-Akhdar escarpment draining north into the Mediterranean Sea (22.38°–22.74° E, 32.52°–32.82° N; 62,901 residents). Two rockfill-earthen flood-retention structures, the upper Abu Mansour Dam (22.5771° E, 32.6594° N, ~13 km upstream) and the lower Al-Bilad Dam (22.6314° E, 32.7531° N, ~1 km upstream of central Derna, both verified from `EMSR696_AOI01_GRA_PRODUCT_facilitiesA/L_v1`), sat along the narrow incised canyon above Derna's coastal alluvial fan.

*Table 1. Hydro-geomorphic characteristics and audited independent validation benchmarks for Maiduguri (Nigeria, 2024) and Derna (Libya, 2023).*

| Dimension | Maiduguri, Nigeria (Sep 2024) | Derna, Libya (Sep 2023) |
|---|---|---|
| Climatic regime | Semi-arid Sahel (West African Monsoon) | Semi-arid Mediterranean coast (Medicane) |
| Watershed geomorphology | Low-relief alluvial basin (Ngadda to Lake Chad) | Steep incised karstic canyon (Wadi Derna to Sea) |
| HydroBASINS L12 scope | 22 sub-basins (2,886.7 km²) | 10 sub-basins (1,587.7 km²) |
| Verified dam location(s) | Alau Dam (13.2791° E, 11.7229° N) | Abu Mansour (22.5771° E, 32.6594° N) & Al-Bilad (22.6314° E, 32.7531° N) |
| Cascade flow regime | Single breach; prolonged lateral inundation | Sequential twin-dam failure; brief high-velocity surge |
| EMS audited extent & class | `EMSR753 MONIT01`: 73.52 km² (100.0% standing water) | `EMSR696 AOI01`: 6.24 km² (96.6% flood trace, 3.4% water) |
| EMS graded structures | 1,837 affected built-up polygons | 3,979 graded buildings (3,100 damaged, 876 destroyed) |
| UNOSAT vector product | `FL20240902NGA` (5–9 Sep VIIRS pre-breach only) | `FL20230912LBY` Pléiades (4.96 km²; 2,217 structures) |

### 2.2 Cloud Datasets and Audited Validation Vectors

All primary remote-sensing, terrain, land-cover, and exposure inputs were loaded directly from the GEE Data Catalog: CHIRPS Daily v2.0 (`UCSB-CHG/CHIRPS/DAILY`, ~5.5 km), GPM IMERG Final v07 (`NASA/GPM_L3/IMERG_V07`, ~11 km, 30-min intervals), Sentinel-1 IW GRD VV/VH (`COPERNICUS/S1_GRD`, 10 m), Sentinel-2 SR Harmonized (`COPERNICUS/S2_SR_HARMONIZED`, 10–20 m), Copernicus DEM GLO-30 (`COPERNICUS/DEM/GLO30`, 30 m), MERIT Hydro v1.0.1 (`MERIT/Hydro/v1_0_1`, 90 m; Yamazaki et al., 2019), ESA WorldCover v200 (`ESA/WorldCover/v200`, 10 m; Zanaga et al., 2022), JRC Global Surface Water v1.4 (`JRC/GSW1_4/GlobalSurfaceWater`, 30 m; Pekel et al., 2016), OpenLandMap USDA Soil Texture (`OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02`, 250 m), WorldPop 2020 (`WorldPop/GP/100m/pop`, 100 m), and Google Open Buildings v3 (`GOOGLE/Research/open-buildings/v3/polygons`, confidence ≥ 0.75).

Independent validation vectors were downloaded programmatically from the Copernicus EMS Rapid Mapping Dashboard REST API (`EMSR753` initial and `MONIT01`; `EMSR696` AOI01 Derna) and the Humanitarian Data Exchange CKAN API (`FL20230912LBY`, `FL20240902NGA`) with SHA-256 provenance logging (`scripts/download_validation_data.py`). All 107 extracted shapefiles were checked for projection (`EPSG:4326`), feature counts, bounding boxes, and attribute tables (`scripts/prepare_validation_data.py`) before uploading the relevant layers to GEE Assets.

This pre-analysis audit revealed two important details about the validation data. First, in Maiduguri, `EMSR753 MONIT01` delineated 73.52 km² across 58 polygons (100.0% labeled `"Flooded area"`), compared with only 16.62 km² in the initial `GRA_PRODUCT` release. Meanwhile, the UNOSAT `FL20240902NGA` shapefile (`VIIRS_20240905_20240909`) represented coarse 375 m pre-breach antecedent flooding from 5–9 September rather than post-breach urban inundation, so `EMSR753 MONIT01` was used as the post-breach Maiduguri benchmark. Second, in Derna, `EMSR696` (`n = 26` polygons, 6.24 km²) classified 6.03 km² (96.6%) as `"Flood trace"` and only 0.21 km² (3.4%) as `"Flooded area"`, confirming that nearly all water had already drained to the sea prior to mapping. Derna outputs were therefore cross-checked against both `EMSR696` and UNOSAT's 13 September 2023 Pléiades flood extent (4.96 km²; 2,217 affected structures).

![Fig. 1. Study areas and coupled Catchment Runoff-Flood Conditioning Index (CRFCI, 30 m) across (a) Maiduguri / Ngadda River Basin, Nigeria (22 HydroBASINS L12) and (b) Wadi Derna Basin and coast, Libya (10 HydroBASINS L12), with verified dam breach locations and Copernicus EMS validation AOIs.](../figures/fig1_study_areas_and_susceptibility.png)

---

## 3. Methodology and Software Architecture

The workflow is organized into a single self-contained GEE JavaScript file (`gee/africa_dam_flood_cascades_pipeline.js`, 1,128 lines, no external `require()` imports) supported by five zero-dependency Python 3 utilities (`scripts/`, 2,964 lines) for validation downloading, shapefile auditing, statistical plotting, and BigTIFF cartographic rendering. Running the entire cloud pipeline from one script simplifies version control and allows toggling individual stages or switching study areas from a short header configuration block.

### 3.1 Stage 1: Hydrometeorological Triggers and Reservoir Monitoring

Event-window, 1-day peak, 3-day, 7-day, and 30-day cumulative precipitation totals were derived from CHIRPS Daily v2.0 alongside standardized anomalies ($z$-scores and percentage of normal) relative to same-calendar-window baselines (2001–2023 for Maiduguri; 2001–2022 for Derna), applying a 1.0 mm floor on standard deviation in arid pixels to avoid division instabilities. Sub-daily rainfall intensity (maximum 30-min rate in mm/hr, 48-hr storm peak, and daily basin averages and maxima) was computed from GPM IMERG v07 by multiplying half-hourly rain rates (`precipitation`) by 0.5 hr.

To track reservoir storage before and after failure, Sentinel-2 SR Harmonized images (`CLOUDY_PIXEL_PERCENTAGE < 60%`) were masked using the Scene Classification Layer (`SCL`, excluding classes 0, 1, 3, 8, 9, 10, and 11) and `QA60` cloud flags, then composited into monthly (2020–2024) and bi-weekly (±6 months around the breach) medians within impoundment boxes (`Alau Reservoir`: 13.220°–13.335° E, 11.635°–11.735° N; `Abu Mansour Wadi`: 22.545°–22.605° E, 32.625°–32.670° N). Surface water area (km²) was computed using both `MNDWI > 0.0` (capturing turbid semi-arid margins) and a stricter open-water rule (`MNDWI > 0.10` and `NDWI > -0.05`), retaining only composites with at least 65–70% clear-sky pixel coverage.

### 3.2 Stage 2: Catchment Runoff and Flash-Flood Conditioning Index (CRFCI)

A 30 m Catchment Runoff and Flash-Flood Conditioning Index (CRFCI) was built from six conditioning variables normalized onto fixed physical `[0, 1]` bounds so scores remain directly comparable across both watersheds. Floodplain elevation (`f_hand`, weight 0.24) was obtained by inversely normalizing MERIT Hydro Height Above Nearest Drainage (`HAND`) over `[0, 15 m]`. Hydro-geomorphic convergence and flow energy (`f_convergence`, weight 0.18) combined the Topographic Wetness Index ($\text{TWI} = \ln(a / \tan\beta)$, representing low-relief ponding) and Stream Power Index ($\text{SPI} = \ln(a \tan\beta + 1)$, representing steep-channel erosive energy), derived from Copernicus DEM GLO-30 (with native 30 m projection assigned prior to `ee.Terrain.slope`) and MERIT Hydro upstream drainage area (`upa`).

Downstream proximity to the failed dams (`f_dam_corridor`, weight 0.20) was modeled using a pixelwise valley-confined exponential decay combining minimum metric distance $d_{\min}$ from the verified dam breach coordinates, an upstream elevation gate ($\mathbf{1}_{z \le z_{\text{dam}} + 5}$), and `HAND` valley confinement:

$$f_{\text{dam\_corridor}} = \mathbf{1}_{z \le z_{\text{dam}}+5} \cdot \frac{\exp(-d_{\min} / L_{\text{decay}})}{1 + \text{HAND} / 8}$$

with $L_{\text{decay}} = 18\text{ km}$ for Maiduguri and $10\text{ km}$ for Derna. Surface runoff potential (`f_runoff_cover`, weight 0.14) remapped 10 m ESA WorldCover v200 classes (built-up = 0.95, water = 0.90, bare/sparse = 0.78, cropland = 0.55, grass/shrub = 0.45, trees = 0.25), while soil infiltration impedance (`f_soil_runoff`, weight 0.09) remapped OpenLandMap 0 cm USDA texture classes from clay (0.95) to sand (0.20). Finally, the event rainfall trigger (`f_rain_trigger`, weight 0.15) normalized Stage 1 CHIRPS anomalies across $z \in [0, 5]$. Both static (`crfci_static`) and coupled (`crfci_coupled`) indices were generated and binned into four susceptibility tiers (Low `< 0.35`, Moderate `0.35–0.55`, High `0.55–0.72`, Very High `≥ 0.72`).

### 3.3 Stage 3: Multi-Sensor Flood, Scour, and Urban Disruption Fusion

To isolate how individual sensors behave across contrasting landscapes, four binary detection layers were constructed separately and then merged. First, Sentinel-1 IW GRD ascending and descending passes were processed independently (temporal median pre-event vs. minimum event backscatter in Float32, speckle-filtered once on the temporal composites with a 30 m circular median) to avoid orbit viewing-geometry artifacts. Open-water SAR pixels (`flood_sar_only`) were identified using calibrated thresholds ($\Delta\text{VH} \le -2.5\text{ dB}$ and $\text{VH}_{\text{post}} \le -18\text{ dB}$, or $\Delta\text{VV} \le -2.5\text{ dB}$ and $\text{VV}_{\text{post}} \le -14\text{ dB}$) combined with a bounded-Otsu $\Delta\text{VH}$ threshold clamped to $[-5.5, -1.8]\text{ dB}$. Pixels were masked for permanent water (JRC GSW occurrence ≥ 80% or seasonality ≥ 10 months), steep slopes ($\ge 15^\circ$), and upland `HAND` ($> 15\text{ m}$ in Maiduguri; $> 25\text{ m}$ in Derna), followed by 3×3 morphological opening.

Second, to capture floodwater and structural disturbance inside built-up areas where SAR open-water drops fail, we computed a standardized urban backscatter-disruption score (`impact_sar_urban`) inside low-HAND ESA WorldCover built-up pixels (class 50):

$$Z_{\text{urban}} = \max\!\left(\frac{|\text{VV}_{\text{post}} - \text{VV}_{\text{pre}}|}{\max(\sigma_{\text{VV}}, 0.75)},\;\frac{|\text{VH}_{\text{post}} - \text{VH}_{\text{pre}}|}{\max(\sigma_{\text{VH}}, 0.75)}\right)$$

flagging pixels with $Z_{\text{urban}} \ge 2.5$ and $|\Delta\sigma^0| \ge 2.0\text{ dB}$. Third, optical water expansion (`flood_s2_water`) flagged valid-domain Sentinel-2 pixels where $\Delta\text{MNDWI} \ge 0.20$ and $\text{MNDWI}_{\text{post}} \ge -0.05$ between pre-event median and post-event `MNDWI` quality-mosaic composites. Fourth, rapid-recession scour, mud deposition, and urban surface alteration (`impact_s2_scour_mud`) were detected strictly inside the low-HAND valley floor (`HAND ≤ 10 m` in Maiduguri; `≤ 22 m` in Derna; slope `< 22°`) by combining vegetation stripping ($\Delta\text{NDVI} \le -0.18$ and $\Delta\text{BSI} \ge 0.08$), fresh silt deposition ($\Delta\text{NDTI} \ge 0.06$ and 6-band spectral Euclidean change $\ge 0.14$), and urban spectral disturbance (spectral change $\ge 0.16$ with $\Delta\text{BSI} \ge 0.05$ or $\Delta\text{MNDWI} \ge 0.10$). The fused hybrid footprint (`cascade_hybrid_footprint`) is the logical union of all four layers, accompanied by a categorical source attribution band (`cascade_source_code`).

### 3.4 Stages 4–5: Stratified Validation, PCUFZ Zoning, and Exposure Accounting

Each detection configuration (`S1_SAR_ONLY`, `S2_WATER_ONLY`, `S1_S2_WATER_UNION`, and `HYBRID_CASCADE`) was validated strictly within the official Copernicus EMS operational mapping AOIs (`EMSR753` and `EMSR696`, plus `UNOSAT PHR` in Derna) at 20 m scale. From pixel-level confusion matrices we computed IoU (CSI), F1-score, Precision, Recall (POD), False Alarm Ratio (FAR), Overall Accuracy, and Cohen's $\kappa$ overall (`ALL`) and stratified across `URBAN` (WorldCover 50), `CROPLAND` (40), and `BARE_WADI_VEG` (10, 20, 30, 60). In addition, damaged-building hit rates were computed across all 1,837 `EMSR753` built-up polygons in Maiduguri and 3,979 `EMSR696` building points in Derna using both exact-pixel overlap and a 30 m buffer.

In Stage 5, `crfci_coupled` and `cascade_hybrid_footprint` were combined into a four-class Potential Cascading Urban Flood Hazard Zone (`PCUFZ`) raster: Class 1 (Low), Class 2 (Moderate: high susceptibility without detected impact, or low susceptibility with isolated impact), Class 3 (High: `0.35 ≤ CRFCI < 0.65` with impact), and Class 4 (Very High: `CRFCI ≥ 0.65` with impact). WorldPop 2020 population, WorldCover affected land area, and Google Open Buildings v3 counts and footprint areas were then summarized per HydroBASINS Level-12 sub-basin.

### 3.5 Cloud-Computing Architecture, Optimization, and Local Software Stack

Executing all six stages at 20–30 m resolution within GEE's interactive and batch quotas required addressing several practical bottlenecks that frequently arise in regional Earth observation pipelines. Early versions of Stage 2 used `ee.Image.cumulativeCost(maxDistance = 50000)` to compute valley-floor distance from the failed dams. While reasonable in interactive previews, exporting `S2_CRFCI_30m` and `S5_PCUFZ_30m` stalled for more than two hours without finishing because GEE's export scheduler splits the region into hundreds of 256×256 output tiles and re-runs the Dijkstra solver from scratch across a +50 km input halo (`100 × 100 km`) for each tile. Replacing `cumulativeCost` with the analytical `ee.Image.pixelLonLat()` distance gated by dam elevation and `HAND` reduced per-tile work to O(1) pixelwise arithmetic with zero neighborhood halo, bringing those 30 m exports down to roughly 1–2 minutes.

A second bottleneck appeared in Stage 4, where running 16 to 20 separate `reduceRegion()` calls across models, land-cover strata, and benchmarks triggered GEE's `Too many concurrent aggregations` error when both study areas ran together. Stacking all 64–80 confusion-matrix area bands (`tp`, `fp`, `fn`, `tn` per model and stratum) into one Float32 image collapsed stratified validation into a single `reduceRegion()` call per study area, resolving concurrency failures and speeding up console evaluation roughly tenfold. Two additional adjustments improved runtime without altering accuracy: applying the 30 m SAR speckle filter once to the temporal composites rather than to each of the 15–25 individual Sentinel-1 scenes, and substituting 3×3 morphological opening (`focal_min`/`focal_max`) for `connectedPixelCount(16)` during despeckling. For building exposure across Maiduguri (396,584 structures), iterating `filterBounds(basinGeom)` per HydroBASINS polygon took advantage of GEE's spatial index rather than loading the entire basin's building collection into a single worker.

On the local side, all companion Python tools (`scripts/`) were written without external `pip` geospatial dependencies so the repository remains reproducible across standard Linux environments without GDAL or conda conflicts. Using only the Python 3 standard library and `ctypes` bindings to system libraries (`libtiff.so.6`, `librsvg-2`, `libcairo`), the scripts handle binary ESRI Shapefile and DBF auditing with analytical WGS84 Transverse Mercator inverse projection (`prepare_validation_data.py`), tiled BigTIFF LZW decoding (`render_spatial_maps.py`), and 300-DPI vector-over-raster figure and map generation (`generate_figures.py`, `render_spatial_maps.py`).

---

## 4. Results

### 4.1 Rainfall Triggers and Pre-Breach Reservoir Dynamics (Stage 1)

Stage 1 outputs show two very different hydrometeorological and impoundment pathways preceding the failures (Fig. 2, Table 2). Across the 22 Ngadda sub-basins around Maiduguri, CHIRPS recorded sustained monsoonal rainfall averaging 251.6 mm over the 30 days ending 10 September 2024 (`max = 275.5 mm`, $z = +1.14$ to $+1.33$), including 91.0 mm during the 1–14 September window (144% of the 2001–2023 mean; $z = +1.20$, `max = +1.54`). GPM IMERG v07 produced a consistent event total (77.3 mm mean, 104.0 mm max), with peak daily rain on 2 September 2024 (26.4 mm basin mean; peak 30-min rate 15.4 mm/hr). Multi-year Sentinel-2 MNDWI composites from 2020 to 2024 show Alau Reservoir fluctuating seasonally between roughly 12 and 25 km² and standing near capacity at 19.82 km² in July 2024 before dropping to 12.47 km² in late October and early November 2024, a 37% surface-area reduction following the 10 September breach.

In Wadi Derna, antecedent moisture was minimal and the upper Abu Mansour impoundment remained optically dry (`0.000 km²`) across all 12 bi-weekly Sentinel-2 composites from March to early September 2023. On 10 September 2023, GPM IMERG v07 recorded a sharp convective cloudburst averaging 90.6 mm across the 10 sub-basins in 24 hours, reaching a grid maximum of 173.8 mm/day and a peak 30-min rate of 61.6 mm/hr (4.0× Maiduguri's peak intensity), with a 9–12 September event average of 116.0 mm (`max = 154.1 mm`). Following the collapse, only 0.059 km² of temporary ponding appeared in the upper wadi box before returning to `0.000 km²` in October.

Comparing the two rainfall products highlights a substantial discrepancy in Libya. While CHIRPS Daily tracked Maiduguri's monsoonal rainfall closely (91.0 mm vs. IMERG 77.3 mm), CHIRPS recorded just 1.4 mm mean (`max = 3.4 mm`) over Derna during Storm Daniel, roughly 83 times lower than IMERG's 116.0 mm mean. This omission likely reflects sparse real-time gauge reporting in eastern Libya combined with infrared cold-cloud-duration calibration biases during warm-core Mediterranean cyclones.

*Table 2. Stage 1 hydrometeorological trigger statistics (CHIRPS Daily v2.0 vs. GPM IMERG v07) and Sentinel-2 MNDWI pre- and post-breach reservoir surface areas.*

| Hydrometeorological / Reservoir Metric | Maiduguri (Nigeria, 2024) | Derna (Libya, 2023) |
|---|---|---|
| CHIRPS event rainfall mean / max (mm) | 91.0 / 100.6 (144% normal) | 1.4 / 3.4 *(medicane omission)* |
| CHIRPS 30-day antecedent mean (mm) / $z$ | 251.6 / +1.14 (max +1.33) | 1.4 / +1.41 |
| GPM IMERG v07 event mean / max (mm) | 77.3 / 104.0 | **116.0 / 154.1** |
| IMERG peak day mean / max (mm) | 26.4 / 34.9 (2 Sep 2024) | **90.6 / 173.8 (10 Sep 2023)** |
| IMERG peak 30-min rain rate (mm/hr) | 15.4 | **61.6 (4.0× Maiduguri)** |
| Pre-breach reservoir area (S2 MNDWI > 0) | 19.82 km² (Jul 2024; near capacity) | 0.000 km² (dry ephemeral wadi) |
| Post-breach reservoir area (S2 MNDWI > 0) | 12.47 km² (Oct–Nov; −37% drawdown) | 0.059 km² transient → 0.000 km² |

![Fig. 2. Stage 1 hydrometeorological triggers and reservoir dynamics: (a) Maiduguri daily CHIRPS/IMERG and cumulative rainfall; (b) Derna Storm Daniel IMERG cloudburst versus CHIRPS underestimation; (c) Alau Reservoir 2020–2024 monthly S2 MNDWI series showing post-breach drawdown; (d) bi-weekly impoundment contrast relative to breach day.](../figures/fig2_rainfall_and_reservoir_dynamics.png)

### 4.2 Stratified Multi-Sensor Validation (Stages 3 and 4)

Independent evaluation against Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) confirms both severe urban SAR omission in Maiduguri and rapid-recession limits in Derna (Fig. 3, Fig. 4, Table 3).

In Maiduguri (`EMSR753 MONIT01`, 73.52 km² standing water), single-sensor `S1_SAR_ONLY` achieved high precision (0.946; FAR = 0.054) but low recall (25.8%; IoU = 0.254, F1 = 0.405, $\kappa = 0.281$). Stratifying by land cover isolates the cause: SAR performed moderately over cropland (F1 = 0.509) and bare or vegetated land (F1 = 0.564), but failed almost completely inside the urban core (F1 = 0.033, IoU = 0.017, Recall = 1.7%), capturing only 42.7 ha of the 2,392.7 ha flooded urban area and just 0.6% of the 1,837 EMS damaged built-up polygons. Adding Sentinel-2 optical water (`S2_WATER_ONLY`, overall F1 = 0.672, urban F1 = 0.453) and fusing SAR water, optical water, optical scour/mud, and SAR urban backscatter disruption (`HYBRID_CASCADE`) raised overall accuracy to F1 = 0.726, IoU = 0.570, Precision = 0.940 (FAR = 0.060), Recall = 59.2%, and $\kappa = 0.602$ (+124% IoU and +79% F1 over SAR-only). Urban F1 increased 18-fold from 0.033 to 0.585 (IoU 24× from 0.017 to 0.413; Precision = 0.891), cropland and bare/vegetated F1 reached 0.789 and 0.783, and the damaged-building hit rate increased 55-fold to 33.0% exact overlap and 46.1% within 30 m.

In Derna, because 96.6% of the `EMSR696` extent (6.24 km²) had already drained to the sea as dry flood traces, `S2_WATER_ONLY` detected only 13.9 ha (Recall = 1.8%, F1 = 0.035 vs. EMS; F1 = 0.014 vs. UNOSAT Pléiades). `S1_SAR_ONLY` yielded F1 = 0.259 (IoU = 0.149, Precision = 0.400, Recall = 19.2%) against EMS and F1 = 0.202 (IoU = 0.112) against UNOSAT Pléiades, with elevated false alarms (FAR = 0.600) from post-storm wetting on karst surfaces. Incorporating Sentinel-2 scour/mud and SAR urban disruption (`HYBRID_CASCADE`) improved both precision and recall across every stratum and benchmark: Copernicus EMS IoU rose by 42% (0.149 to 0.211), F1 rose by 34% (0.259 to 0.348), Precision rose from 0.400 to 0.476, and $\kappa$ rose from 0.203 to 0.291, reaching F1 = 0.405 in wadi/bare areas and 0.410 in cropland. Against UNOSAT Pléiades, hybrid fusion raised IoU by 61% (0.112 to 0.180), F1 by 51% (0.202 to 0.305), and $\kappa$ by 71% (0.146 to 0.250), while improving hit rates on Derna's 3,979 EMS-graded structures from 12.2% (SAR) to 15.9% exact and 31.2% within 30 m.

*Table 3. Stratified pixel-level validation metrics (20 m) comparing single-sensor SAR, optical water, water union, and the hybrid cascade detector against independent Copernicus EMS and UNOSAT Pléiades benchmarks.*

| Site & Benchmark | Stratum | Model | IoU (CSI) | F1-Score | Precision | Recall (POD) | FAR | Cohen's $\kappa$ |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Maiduguri (`EMSR753`) | ALL (7,349 ha) | `S1_SAR_ONLY` | 0.254 | 0.405 | 0.946 | 0.258 | 0.054 | 0.281 |
| | | `S2_WATER_ONLY` | 0.506 | 0.672 | 0.969 | 0.515 | 0.031 | 0.545 |
| | | `S1_S2_WATER_UNION` | 0.536 | 0.698 | 0.962 | 0.547 | 0.038 | 0.573 |
| | | **`HYBRID_CASCADE`** | **0.570** | **0.726** | **0.940** | **0.592** | **0.060** | **0.602** |
| Maiduguri (`EMSR753`) | URBAN (2,393 ha) | `S1_SAR_ONLY` | 0.017 | 0.033 | 0.949 | 0.017 | 0.051 | 0.022 |
| | | **`HYBRID_CASCADE`** | **0.413** | **0.585** | **0.891** | **0.435** | **0.109** | **0.472** |
| Maiduguri (`EMSR753`) | CROPLAND (2,753 ha) | `S1_SAR_ONLY` | 0.341 | 0.509 | 0.965 | 0.346 | 0.035 | 0.362 |
| | | **`HYBRID_CASCADE`** | **0.652** | **0.789** | **0.970** | **0.665** | **0.030** | **0.673** |
| Maiduguri (`EMSR753`) | BARE/VEG (2,176 ha) | `S1_SAR_ONLY` | 0.393 | 0.564 | 0.935 | 0.404 | 0.065 | 0.386 |
| | | **`HYBRID_CASCADE`** | **0.643** | **0.783** | **0.949** | **0.666** | **0.051** | **0.639** |
| Derna (`EMSR696`) | ALL (624 ha) | `S1_SAR_ONLY` | 0.149 | 0.259 | 0.400 | 0.192 | 0.600 | 0.203 |
| | | `S2_WATER_ONLY` | 0.018 | 0.035 | 0.810 | 0.018 | 0.190 | 0.031 |
| | | **`HYBRID_CASCADE`** | **0.211** | **0.348** | **0.476** | **0.274** | **0.524** | **0.291** |
| Derna (`EMSR696`) | URBAN (284 ha) | `S1_SAR_ONLY` | 0.111 | 0.199 | 0.519 | 0.123 | 0.481 | 0.129 |
| | | **`HYBRID_CASCADE`** | **0.149** | **0.260** | **0.586** | **0.167** | **0.414** | **0.184** |
| Derna (`EMSR696`) | BARE/WADI (326 ha) | `S1_SAR_ONLY` | 0.179 | 0.304 | 0.374 | 0.257 | 0.626 | 0.252 |
| | | **`HYBRID_CASCADE`** | **0.254** | **0.405** | **0.450** | **0.368** | **0.550** | **0.355** |
| Derna (`UNOSAT PHR`) | ALL (497 ha) | `S1_SAR_ONLY` | 0.112 | 0.202 | 0.269 | 0.162 | 0.731 | 0.146 |
| | | **`HYBRID_CASCADE`** | **0.180** | **0.305** | **0.363** | **0.263** | **0.637** | **0.250** |

![Fig. 3. Independent operational validation across Maiduguri (EMSR753) and Derna (EMSR696 and UNOSAT PHR): (a–b) F1-score (bars) and IoU/CSI (white circles) stratified by land cover; (c) operational damaged-building hit rates comparing S1 SAR-only versus Hybrid Cascade (exact and 30 m buffer).](../figures/fig3_multisensor_validation_comparison.png)

![Fig. 4. High-resolution (20 m) multi-sensor flood and cascade attribution maps zoomed onto operational mapping corridors: (a) Alau Dam to central Maiduguri overlaid with EMSR753 flood polygons; (b) Abu Mansour and Al-Bilad dams to coastal Derna overlaid with EMSR696 and UNOSAT Pléiades outlines.](../figures/fig4_multisensor_cascade_maps.png)

### 4.3 Sub-Basin Hazard Hotspots and Exposure Accounting (Stages 2 and 5)

Coupling `CRFCI` with the multi-sensor footprints (`PCUFZ`, Fig. 5) shows strong spatial concentration in Maiduguri and substantial exposure underestimation under single-sensor SAR (Fig. 6, Table 4). Across Maiduguri's 22 Ngadda sub-basins (1,150,207 residents; 396,584 Google Open Buildings v3 structures), the hybrid cascade footprint covered 216.75 km² (1,511.7 ha urban built-up; 9,062.0 ha cropland), overlapping 274,091 residents (15,764 in PCUFZ Class 4) and 46,622 buildings (273.3 ha total roof area; 3,694 in PCUFZ Class 4). By comparison, `S1_SAR_ONLY` indicated only 41,651 exposed residents and 1,199 exposed buildings, underestimating human exposure by 6.6× and building exposure by 38.9×. Two contiguous sub-basins immediately downstream of Alau Dam (`HYBAS_ID 1121927710`, central Maiduguri: 193,304 exposed residents, 33,373 exposed buildings, 1,192.0 ha urban flooded; and `HYBAS_ID 1120740150`, downstream peri-urban Ngadda: 46,287 exposed residents, 6,575 exposed buildings, 68.36 km² impacted) account for 87.4% of all exposed residents (239,591) and 85.7% of all exposed buildings (39,948).

In Derna (10 sub-basins, 62,901 residents), highest dam-corridor conditioning (`f_dam = 0.045–0.075`) and urban impact (17.0 ha in coastal sub-basin `1120033270`) were concentrated along Wadi Derna, with 2,723 exposed residents overall and 107 in PCUFZ Class 4. Away from the canyon, three flat interior arid sub-basins (`1121674460`, `1121674940`, `1121675470`, all with `f_dam = 0.000`) registered 295.6 km² of SAR backscatter drops caused by Storm Daniel wetting dry desert soil. Coupling the footprints with `f_dam_corridor` inside `CRFCI` and `PCUFZ` prevented these interior wetting zones from registering as Class 4 cascading hotspots. Querying Google Open Buildings v3 across all 10 Derna sub-basins returned zero polygons because Libya falls outside the current Google Open Buildings v3 coverage extent; structural exposure in Derna was therefore anchored to the audited crisis records (3,979 Copernicus EMS graded buildings, including 876 destroyed, and 2,217 UNOSAT Pléiades affected structures).

*Table 4. Priority HydroBASINS Level-12 sub-basin susceptibility, multi-sensor impact, and human and structural exposure summary.*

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

*\*Note: Derna basin-wide Hybrid total includes ~295.6 km² of rain-wetted arid plateau SAR anomalies in non-dam interior sub-basins (`f_dam = 0.000`); inside the EMSR696 operational AOI, Hybrid extent is 3.59 km² versus 6.24 km² EMS reference.*

![Fig. 5. Potential Cascading Urban Flood Hazard Zones (PCUFZ, 30 m) across (a) Maiduguri / Ngadda River Basin and (b) Wadi Derna Basin, highlighting top priority HydroBASINS L12 sub-basins and verified dam breach sites.](../figures/fig5_pcufz_hazard_and_hotspots.png)

![Fig. 6. Sub-basin hotspot concentration and multi-sensor exposure accounting: (a) Maiduguri top-8 HydroBASINS L12 sub-basins showing 87.4% of exposed residents and 85.7% of exposed buildings concentrated in two Ngadda sub-basins; (b) SAR-only underestimation gap (6.6× population, 38.9× buildings in Maiduguri) and Derna operational structural benchmarks.](../figures/fig6_subbasin_hotspots_and_exposure.png)

---

## 5. Discussion

### 5.1 Design Lessons for Multi-Sensor Cloud Hazard Pipelines

The side-by-side comparison of Maiduguri and Derna highlights several practical lessons for operational geospatial computing across semi-arid Africa. First, the large discrepancy between CHIRPS Daily (1.4 mm) and GPM IMERG v07 (116.0 mm mean; 173.8 mm/day peak) during Storm Daniel shows that automated flood-monitoring systems should not depend exclusively on infrared cold-cloud-duration rainfall datasets in Mediterranean or transitional arid basins where local gauge data are sparse. Pairing CHIRPS multi-decadal climatologies (well suited for seasonal Sahelian wetness anomalies such as Maiduguri's 251.6 mm 30-day buildup) with sub-daily microwave IMERG retrievals provides much better coverage across climatic regimes.

Second, Sentinel-2 MNDWI monitoring worked well for Alau Dam, capturing sustained near-capacity storage (~19.8 km²) before the breach and a clear 37% surface-area drawdown afterward. In dry ephemeral detention basins such as Wadi Derna's Abu Mansour dam, however, optical water monitoring shows zero pre-event storage until hours before overtopping, meaning sub-daily rainfall-runoff nowcasting and structural telemetry remain necessary for early warning.

Third, the validation numbers in Maiduguri put concrete magnitudes on urban SAR omission: relying on Sentinel-1 open-water backscatter drops alone missed 98.3% of flooded urban area (F1 = 0.033), 99.4% of EMS-mapped damaged built-up polygons, 84.8% of exposed residents, and 97.4% of exposed Google Open Buildings v3 structures. Combining orbit-separated SAR urban-disruption with Sentinel-2 water and scour layers closed much of this gap (urban F1 = 0.585; overall F1 = 0.726) while keeping false alarms low (FAR = 0.060). In Derna, where 96.6% of the EMS extent was dry flood trace within 24 hours, the same hybrid layers improved IoU by 42% against Copernicus EMS and 61% against UNOSAT Pléiades. Even so, the modest absolute ceiling in Derna (F1 = 0.348) reflects a physical resolution limit of 10–20 m Sentinel imagery during rapid-recession urban surges, where sub-meter optical change detection or InSAR coherence remains necessary for building-level damage grading.

### 5.2 Computational Scalability, Data Gaps, and Limitations

From a geospatial software standpoint, replacing tiled `cumulativeCost` with O(1) pixelwise valley-confined proximity and merging stratified validation into a single multi-band reduction were the two changes that made full 20–30 m regional execution reliable in GEE. Similar patterns should benefit other cloud-based hazard workflows that combine distance-to-source conditioning with multi-stratum accuracy assessment.

Four limitations should be noted when interpreting the outputs. First, PCUFZ maps show spatial co-location between watershed conditioning and satellite-detected flood or scour footprints rather than proving engineering causes of dam failure. Second, intense rainfall over dry arid plateaus (~296 km² in southern interior Derna sub-basins) lowers C-band SAR backscatter in ways that resemble shallow open water; combining detections with `f_dam_corridor` and `HAND` reduces misclassification inside hazard zoning but does not remove all desert wetting noise from raw SAR masks. Third, Google Open Buildings v3 provided rapid exposure counts across 396,584 structures in Maiduguri but returned zero footprints in Libya due to dataset coverage boundaries; regional exposure platforms covering North Africa should therefore supplement Google Open Buildings with Microsoft Global ML Building Footprints or OpenStreetMap data. Fourth, WorldPop 2020 predates recent urban expansion and IDP camp growth in Maiduguri, making our 274,091 exposed-population figure conservative compared with humanitarian displacement reports exceeding 400,000 people. Because the full MIT-licensed workflow runs from one GEE script using public catalog assets, it can be adapted quickly to newer African dam-cascade events such as the May 2025 Mokwa flash flood in Niger State, Nigeria.

---

## 6. Conclusions

We built, optimized, and independently validated an open-source, six-stage GEE pipeline and zero-dependency Python geospatial toolkit for extreme-rainfall and dam-failure cascading urban floods in semi-arid Africa, tested on Maiduguri (Nigeria, 2024) and Derna (Libya, 2023). Replacing 50 km tiled `cumulativeCost` routing with an O(1) pixelwise valley-confined formulation cut 30 m export times from multi-hour timeouts to roughly 1–2 minutes, while single-pass multi-band validation resolved GEE concurrent-aggregation limits across 64–80 confusion-matrix bands.

Across the two events, rainfall and storage pathways differed sharply: Maiduguri followed prolonged monsoonal saturation (251.6 mm over 30 days; Alau Reservoir at 19.8 km² prior to a 37% post-breach drawdown), whereas Derna followed an intense sub-daily medicane cloudburst (GPM IMERG 173.8 mm/day, 61.6 mm/hr) over a dry wadi that CHIRPS Daily missed (1.4 mm mean). Independent validation confirmed that single-sensor Sentinel-1 SAR failed inside urban Maiduguri (urban F1 = 0.033; 0.6% damaged-building hit rate), underestimating exposed population by 6.6× and exposed buildings by 38.9×. Multi-sensor hybrid fusion increased Maiduguri's overall F1 to 0.726 (IoU = 0.570, Precision = 0.940), urban F1 to 0.585, and damaged-building hit rate to 33.0% (46.1% within 30 m), while lifting Derna IoU by 42% against Copernicus EMS and 61% against UNOSAT Pléiades. Finally, HydroBASINS Level-12 aggregation showed that two contiguous Ngadda sub-basins (`1121927710` and `1120740150`) contain 87.4% of Maiduguri's exposed residents (239,591) and 85.7% of its exposed buildings (39,948), offering clear spatial targets for dam-safety upgrades and urban flood resilience planning.

---

## Computer Code Availability

- Name of code: `africa-dam-flood-cascades-gee`
- Developer and contact: Abdulrazak Yahuza, Department of Computer Science, Kaduna Polytechnic, Kaduna, Nigeria (`yahuzaabdulrazak@gmail.com`)
- Year first available: 2026
- Hardware requirements: Standard desktop or laptop with internet connection (satellite computations execute server-side on Google Earth Engine; local auditing and map rendering use <2 GB RAM)
- Software requirements: Google Earth Engine browser Code Editor for `gee/africa_dam_flood_cascades_pipeline.js`; Python 3.10+ (standard library only, using native Linux `libtiff` and `librsvg`/`libcairo` for BigTIFF and PNG rendering)
- Program language: JavaScript (Google Earth Engine API) and Python 3
- Program size: 4,092 lines (~200 KB: 1,128 lines / 52 KB GEE pipeline and 2,964 lines / 148 KB Python scripts)
- License: MIT License
- Source code repository: https://github.com/abdullyahuza/africa-dam-flood-cascades-gee

## Data Availability

All primary satellite, elevation, hydrological, land-cover, and exposure datasets are publicly available in the Google Earth Engine Data Catalog. Independent validation vectors were obtained from the Copernicus Emergency Management Service (`EMSR753` and `EMSR696`, https://mapping.emergency.copernicus.eu/) and UNITAR-UNOSAT via the Humanitarian Data Exchange (`FL20230912LBY` and `FL20240902NGA`, https://data.humdata.org/). Exported CSV summaries, validation audit reports, and high-resolution figures are included in the public GitHub repository (https://github.com/abdullyahuza/africa-dam-flood-cascades-gee).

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
