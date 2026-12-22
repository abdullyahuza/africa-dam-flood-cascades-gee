# A Cloud-Native Multi-Sensor Computing Framework for Extreme-Rainfall and Dam-Failure Cascading Urban Flood Hazards in Semi-Arid Africa

**Abdulrazak Yahuza<sup>1,*</sup>, Francis Eneojo Odubi<sup>1</sup>, Fahad Zayyad Rafindadi<sup>1</sup>, Ismail Muhammed Auwal<sup>2</sup>**

<sup>1</sup>*Department of Computer Science, Federal University of Technology and Vocational Studies, Kaduna (formerly Kaduna Polytechnic), Kaduna, Nigeria*  
<sup>2</sup>*Department of Information Technology, Bayero University Kano, Kano, Nigeria*  
<sup>*</sup>*Corresponding author. E-mail: yahuza.abdulrazak@kadunapolytechnic.edu.ng (A. Yahuza); francisodubi@kadunapolytechnic.edu.ng (F. E. Odubi); zfrafindadi@kadunapolytechnic.edu.ng (F. Z. Rafindadi); iamuhammad.it@buk.edu.ng (I. M. Auwal)*

---

## Abstract

Dam-failure floods triggered by extreme rainfall pose major hazards to semi-arid African cities, yet cloud-based satellite workflows often fail in dense urban areas and steep, fast-draining basins. Single-sensor synthetic aperture radar (SAR) amplitude thresholding suffers severe omission from urban double-bounce scattering, while rapid recession leaves dry flood traces rather than standing water. High-resolution Google Earth Engine (GEE) pipelines also frequently encounter tiled shortest-path timeouts and concurrent-aggregation limits. Here, we present an open-source, six-stage GEE pipeline and zero-dependency Python geospatial toolkit tested on two contrasting cascades: the 10 September 2024 Alau Dam breach in Maiduguri, Nigeria (22 HydroBASINS Level-12 sub-basins, 2,886.7 km²) and the 10–11 September 2023 Storm Daniel twin-dam collapse in Derna, Libya (10 sub-basins, 1,587.7 km²). To ensure 20–30 m scalability, we replace tiled `cumulativeCost` routing with an O(1) pixelwise valley-confined proximity formulation and merge stratified validation into one multi-band reduction. Validated against Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) vectors, single-sensor Sentinel-1 SAR achieved an urban F1 of only 0.033 (1.7% recall; 0.6% damaged-building hit rate) in Maiduguri, underestimating exposed residents by 6.6× and exposed Google Open Buildings v3 structures by 38.9×. Fusing orbit-separated SAR urban-disruption metrics with Sentinel-2 water, turbidity, and scour indices lifted Maiduguri overall F1 to 0.726 (IoU = 0.570, Precision = 0.940), urban F1 to 0.585, and damaged-building capture to 33.0% (46.1% within 30 m). In Derna (96.6% receded flood traces), hybrid fusion raised IoU by 42% against Copernicus EMS (F1 = 0.348) and 61% against UNOSAT Pléiades (F1 = 0.305). Rainfall diagnostics also document an ~83× CHIRPS Daily underestimation of Storm Daniel relative to GPM IMERG v07 (1.4 vs. 116.0 mm mean), while two Ngadda sub-basins concentrate 87.4% of Maiduguri's exposed residents. All MIT-licensed code is openly archived on GitHub.

**Keywords:** Geospatial cloud computing; Google Earth Engine; Multi-sensor fusion; Cascading flood hazards; Dam failure; Sentinel-1 SAR; Sentinel-2; HydroBASINS

---

## 1. Introduction

Urban flood risk in semi-arid Africa is increasingly driven by compound interactions between intense rainfall anomalies, aging earthen or rockfill dams, and settlement growth across floodplains and ephemeral wadis (Zscheischler et al., 2018; Tellman et al., 2021; Boulange et al., 2021). Two events separated by one year illustrate the contrasting physical and remote-sensing challenges of dam-failure cascades. On 10 September 2024, prolonged West African Monsoon rainfall over the Ngadda River catchment preceded a breach at the Alau Dam (~20 km southeast of Maiduguri, Nigeria), flooding dense residential quarters, markets, hospitals, and displacement camps (Copernicus EMS, 2024; OCHA, 2024). One year earlier, on 10–11 September 2023, Mediterranean Storm Daniel dropped heavy convective rain over the steep karstic Wadi Derna basin in Libya, leading to the sequential collapse of the Abu Mansour and Al-Bilad dams and sending a debris-laden surge through central Derna into the sea (Copernicus EMS, 2023; UNOSAT, 2023; Zachariah et al., 2023).

Cloud platforms such as Google Earth Engine (GEE) allow repeatable multi-sensor hazard mapping without local clusters or proprietary GIS licenses (Gorelick et al., 2017; DeVries et al., 2020). However, building a transferable GEE workflow for semi-arid dam cascades exposes three technical gaps. First, regional early-warning pipelines often rely on infrared-calibrated CHIRPS Daily rainfall (Funk et al., 2015), whose reliability against sub-daily microwave GPM IMERG v07 (Huffman et al., 2023) during Mediterranean cyclones versus Sahelian monsoons, and alongside optical Sentinel-2 reservoir monitoring (Xu, 2006), remains rarely benchmarked side by side. Second, single-sensor Sentinel-1 SAR backscatter-drop methods perform well over open cropland (Twele et al., 2016) but miss floodwater in dense cities due to water–wall double-bounce scattering (Mason et al., 2014; Chini et al., 2019), while rapid drainage in steep wadis leaves scoured earth and mud rather than standing water. Third, 20–30 m regional GEE pipelines commonly hit distributed execution bottlenecks during tiled `cumulativeCost` exports, multi-stratum `reduceRegion` loops, and unindexed spatial joins over hundreds of thousands of building footprints (Lehner and Grill, 2013; Tatem, 2017; Sirko et al., 2021).

Here, we present an optimized, open-source, six-stage GEE pipeline paired with a zero-dependency Python auditing and cartographic toolkit, evaluated on Maiduguri (2024) and Derna (2023) against operational Copernicus EMS and UNOSAT vectors. We examine (1) rainfall triggers and pre-breach reservoir dynamics, (2) stratified accuracy gains from multi-sensor SAR–optical fusion, and (3) sub-basin hotspot concentration and SAR-induced exposure underestimation. Spatial overlap is interpreted strictly non-causally: satellite layers quantify co-located meteorological anomalies, reservoir changes, watershed conditioning, and flood or damage footprints, while engineering causes of dam failure are drawn from published assessments.

---

## 2. Study Areas and Data

Study boundaries were delineated using WWF HydroSHEDS HydroBASINS Level-12 (`WWF/HydroSHEDS/v1/Basins/hybas_12`), retaining all sub-basins intersecting the catchment corridors, verified dam locations, and Copernicus EMS mapping extents (Fig. 1, Table 1). The Maiduguri basin (`NGA_MAIDUGURI_2024`) covers 22 sub-basins (2,886.7 km²; 1,150,207 residents) along the low-relief Ngadda River flowing northwest from Alau Dam (breach midpoint 13.2791° E, 11.7229° N) through metropolitan Maiduguri. The Derna basin (`LBY_DERNA_2023`) covers 10 sub-basins (1,587.7 km²; 62,901 residents) across the steep karstic Jabal al-Akhdar escarpment, where Abu Mansour Dam (22.5771° E, 32.6594° N) and Al-Bilad Dam (22.6314° E, 32.7531° N) sat upstream of Derna's coastal alluvial fan.

*Table 1. Comparative characteristics and audited independent validation benchmarks for Maiduguri (2024) and Derna (2023).*

| Dimension | Maiduguri, Nigeria (Sep 2024) | Derna, Libya (Sep 2023) |
|---|---|---|
| Climatic & geomorphic regime | Semi-arid Sahel; low-relief alluvial basin | Semi-arid Mediterranean; steep karstic canyon |
| HydroBASINS L12 scope | 22 sub-basins (2,886.7 km²) | 10 sub-basins (1,587.7 km²) |
| Verified dam location(s) | Alau Dam (13.2791° E, 11.7229° N) | Abu Mansour (22.5771° E, 32.6594° N); Al-Bilad (22.6314° E, 32.7531° N) |
| Flow regime | Single breach; prolonged lateral ponding | Twin-dam collapse; brief high-velocity surge |
| EMS audited extent & class | `EMSR753 MONIT01`: 73.52 km² (100% water) | `EMSR696 AOI01`: 6.24 km² (96.6% flood trace) |
| EMS graded / UNOSAT data | 1,837 built-up polygons (VIIRS pre-breach only) | 3,979 buildings (876 destroyed); PHR 4.96 km² |

All primary Earth observation layers were loaded natively in GEE: CHIRPS Daily v2.0 (~5.5 km), GPM IMERG Final v07 (~11 km, 30-min), Sentinel-1 IW GRD VV/VH (10 m), Sentinel-2 SR Harmonized (10–20 m), Copernicus DEM GLO-30 (30 m), MERIT Hydro v1.0.1 (90 m; Yamazaki et al., 2019), ESA WorldCover v200 (10 m; Zanaga et al., 2022), JRC Global Surface Water v1.4 (30 m; Pekel et al., 2016), OpenLandMap 0 cm USDA Soil Texture (250 m), WorldPop 2020 (100 m), and Google Open Buildings v3 (confidence ≥ 0.75). Independent validation shapefiles were retrieved programmatically via the Copernicus EMS Dashboard API (`EMSR753`, `EMSR696`) and HDX CKAN API (`FL20230912LBY`, `FL20240902NGA`) with SHA-256 logging (`scripts/download_validation_data.py`), audited across all 107 extracted shapefiles for CRS (`EPSG:4326`) and attribute schemas (`scripts/prepare_validation_data.py`), and uploaded to GEE Assets. The audit showed that `EMSR753 MONIT01` mapped 73.52 km² (100% standing water) versus 16.62 km² in the initial product, whereas UNOSAT `FL20240902NGA` reflected coarse pre-breach (5–9 Sep) VIIRS extents; in Derna, 96.6% (6.03 km²) of `EMSR696` was mapped as dry `"Flood trace"`, confirming rapid drainage before satellite overpasses.

![Fig. 1. Study areas and 30 m coupled Catchment Runoff-Flood Conditioning Index (CRFCI) across (a) Maiduguri / Ngadda River Basin, Nigeria (22 HydroBASINS L12) and (b) Wadi Derna Basin, Libya (10 HydroBASINS L12), showing verified dams and Copernicus EMS validation AOIs.](../figures/fig1_study_areas_and_susceptibility.png)

---

## 3. Methodology and Software Architecture

The workflow runs from one self-contained GEE script (`gee/africa_dam_flood_cascades_pipeline.js`, 1,128 lines, no external `require()` imports) paired with five zero-dependency Python 3 utilities (`scripts/`, 2,964 lines).

### 3.1 Rainfall Triggers, Reservoir Monitoring, and Watershed Conditioning (Stages 1–2)

In Stage 1, event-window and 30-day cumulative CHIRPS Daily totals and standardized anomalies (*z*-scores and percentage of normal) were calculated against 2001–2023 (Maiduguri) and 2001–2022 (Derna) climatologies with a 1.0 mm standard-deviation floor in arid pixels. Sub-daily intensity (peak 30-min rate in mm/hr and daily accumulations) was derived from GPM IMERG v07 (`precipitation × 0.5 hr`). Pre- and post-breach reservoir surface areas were tracked inside verified impoundment polygons using cloud/shadow-masked Sentinel-2 SR (`SCL` and `QA60`) monthly (2020–2024) and bi-weekly (±6 months) medians (`MNDWI > 0.0` and strict `MNDWI > 0.10, NDWI > −0.05`), keeping only windows with ≥ 65–70% clear-sky coverage.

In Stage 2, a 30 m Catchment Runoff and Flash-Flood Conditioning Index (CRFCI) combined six variables normalized on fixed `[0, 1]` physical bounds across both sites: inverse MERIT Hydro `HAND` over `[0, 15 m]` (weight 0.24); blended Topographic Wetness Index (`TWI = ln(a / tan β)`) and Stream Power Index (`SPI = ln(a tan β + 1)`) from Copernicus DEM GLO-30 and MERIT `upa` (0.18); downstream dam-corridor proximity (0.20); remapped WorldCover runoff weights from built-up (0.95) to trees (0.25) (0.14); remapped OpenLandMap USDA soil texture from clay (0.95) to sand (0.20) (0.09); and Stage 1 CHIRPS anomaly over *z* ∈ [0, 5] (0.15). Downstream proximity to the failed dam(s) was computed via a pixelwise valley-confined exponential decay:

[[EQ1]]

where *I*(*z* ≤ *z*<sub>dam</sub> + 5) zeroes pixels more than 5 m above the dam crest, *d*<sub>min</sub> is minimum metric distance from the verified dam point(s), and *L*<sub>decay</sub> is 18 km (Maiduguri) or 10 km (Derna).

### 3.2 Multi-Sensor Flood, Scour, and Urban Disruption Fusion (Stage 3)

Four binary impact layers were derived and fused. First, Sentinel-1 IW GRD ascending and descending passes were processed separately (temporal median pre-event vs. minimum event backscatter in Float32, speckle-filtered once on temporal composites with a 30 m circle median). Open-water SAR pixels (`flood_sar_only`) combined fixed thresholds (ΔVH ≤ −2.5 dB and VH<sub>post</sub> ≤ −18 dB, or ΔVV ≤ −2.5 dB and VV<sub>post</sub> ≤ −14 dB) with a bounded-Otsu ΔVH threshold clamped to `[−5.5, −1.8] dB`, masked for JRC permanent water (occurrence ≥ 80% or seasonality ≥ 10 months), slope ≥ 15°, and upland `HAND` (> 15 m Maiduguri; > 25 m Derna), followed by 3×3 morphological opening.

Second, inside low-HAND WorldCover built-up pixels (class 50), a standardized SAR urban backscatter-disruption score (`impact_sar_urban`) captured both double-bounce water gain and building-collapse loss:

[[EQ2]]

flagging pixels with *Z*<sub>urban</sub> ≥ 2.5 and |Δσ<sup>0</sup>| ≥ 2.0 dB. Third, optical water expansion (`flood_s2_water`) flagged valid-domain Sentinel-2 pixels with ΔMNDWI ≥ 0.20 and MNDWI<sub>post</sub> ≥ −0.05. Fourth, low-HAND valley scour, mud deposition, and urban spectral change (`impact_s2_scour_mud`; `HAND` ≤ 10 m Maiduguri, ≤ 22 m Derna, slope < 22°) combined vegetation stripping (ΔNDVI ≤ −0.18, ΔBSI ≥ 0.08), fresh silt deposition (ΔNDTI ≥ 0.06, 6-band Euclidean spectral change ≥ 0.14), and urban disturbance (spectral change ≥ 0.16 with ΔBSI ≥ 0.05 or ΔMNDWI ≥ 0.10). Their union defines `cascade_hybrid_footprint` alongside a 4-class attribution layer (`cascade_source_code`).

### 3.3 Stratified Validation, Exposure Zoning, and Cloud Optimization (Stages 4–5)

All detectors were evaluated inside official Copernicus EMS AOIs (`EMSR753`, `EMSR696`, and `UNOSAT PHR` in Derna) at 20 m scale for IoU, F1, Precision, Recall, FAR, and Cohen's κ across `ALL`, `URBAN`, `CROPLAND`, and `BARE_WADI_VEG`, plus damaged-building hit rates across 1,837 `EMSR753` polygons and 3,979 `EMSR696` points (exact and 30 m buffer). Stage 5 combined `crfci_coupled` and `cascade_hybrid_footprint` into four Potential Cascading Urban Flood Hazard Zones (`PCUFZ`: Class 1 Low to Class 4 Very High where `CRFCI ≥ 0.65` overlaps impact) and summarized WorldPop 2020 population, WorldCover affected hectares, and Google Open Buildings v3 counts per HydroBASINS Level-12 sub-basin.

Two GEE engineering optimizations proved essential for reliable 20–30 m execution. First, early prototypes using `ee.Image.cumulativeCost(maxDistance = 50000)` stalled for over two hours during 30 m GeoTIFF exports because GEE re-runs Dijkstra's solver across a +50 km halo for every 256×256 tile; replacing it with Eq. (1) via `ee.Image.pixelLonLat()` reduced per-tile complexity to O(1) arithmetic and cut exports to ~1–2 minutes. Second, evaluating 16–20 stratified `reduceRegion` calls triggered GEE's concurrent-aggregation error; stacking all 64–80 confusion-matrix bands into one Float32 image collapsed validation into a single `reduceRegion()` pass per site. Composite-first SAR speckle filtering, 3×3 morphological opening (replacing `connectedPixelCount`), and per-sub-basin `filterBounds` queries on Open Buildings v3 further reduced runtime. Locally, all Python utilities rely strictly on the Python 3 standard library plus `ctypes` bindings (`libtiff.so.6`, `librsvg-2`, `libcairo`) for shapefile auditing, BigTIFF decoding, and 300-DPI rendering without GDAL or conda dependencies.

---

## 4. Results

### 4.1 Rainfall Triggers and Reservoir Dynamics (Stage 1)

Stage 1 reveals contrasting preconditioning pathways (Fig. 2, Table 2). Around Maiduguri, sustained monsoonal rain averaged 251.6 mm over the 30 days ending 10 September 2024 (91.0 mm during 1–14 Sep, 144% of normal; IMERG 77.3 mm, peak rate 15.4 mm/hr on 2 Sep). Sentinel-2 MNDWI time series (2020–2024) show Alau Reservoir near capacity at 19.82 km² in July 2024 before dropping 37% to 12.47 km² in October–November after the breach. In Derna, the upper Abu Mansour impoundment stayed completely dry (`0.000 km²`) through all 12 pre-event bi-weekly windows until Storm Daniel delivered a 10 September cloudburst averaging 90.6 mm in 24 h (grid max 173.8 mm/day; peak rate 61.6 mm/hr, 4.0× Maiduguri) in GPM IMERG v07, leaving only 0.059 km² of transient post-storm ponding. Notably, CHIRPS Daily severely underestimated Storm Daniel over coastal Libya (1.4 mm mean vs. IMERG 116.0 mm), an ~83× discrepancy reflecting sparse gauge reporting and infrared cold-cloud-duration biases in Mediterranean medicanes.

*Table 2. Stage 1 precipitation statistics (CHIRPS Daily v2.0 vs. GPM IMERG v07) and Sentinel-2 MNDWI reservoir areas.*

| Metric | Maiduguri (Nigeria, 2024) | Derna (Libya, 2023) |
|---|---|---|
| CHIRPS event mean / max (mm) | 91.0 / 100.6 (144% normal) | 1.4 / 3.4 *(medicane omission)* |
| CHIRPS 30-day mean (mm) / *z* | 251.6 / +1.14 (max +1.33) | 1.4 / +1.41 |
| GPM IMERG v07 event mean / max (mm) | 77.3 / 104.0 | **116.0 / 154.1** |
| IMERG peak day mean / max (mm) | 26.4 / 34.9 (2 Sep 2024) | **90.6 / 173.8 (10 Sep 2023)** |
| IMERG peak 30-min rate (mm/hr) | 15.4 | **61.6 (4.0× Maiduguri)** |
| Pre- / post-breach reservoir area (km²) | 19.82 (Jul) → 12.47 (−37%) | 0.000 → 0.059 → 0.000 |

![Fig. 2. Stage 1 rainfall triggers and reservoir dynamics: (a) Maiduguri daily CHIRPS/IMERG and cumulative rain; (b) Derna Storm Daniel IMERG cloudburst vs. CHIRPS gap; (c) Alau Reservoir 2020–2024 monthly S2 MNDWI series; (d) bi-weekly impoundment contrast relative to breach day.](../figures/fig2_rainfall_and_reservoir_dynamics.png)

### 4.2 Stratified Multi-Sensor Validation (Stages 3 and 4)

Validation against Copernicus EMS and UNOSAT Pléiades confirms severe urban SAR omission in Maiduguri and rapid-recession limits in Derna (Fig. 3, Fig. 4, Table 3). In Maiduguri (`EMSR753`, 73.52 km² standing water), `S1_SAR_ONLY` achieved high precision (0.946) but low overall recall (25.8%; F1 = 0.405), failing almost completely in urban areas (F1 = 0.033, IoU = 0.017, Recall = 1.7%, mapping 42.7 of 2,392.7 flooded urban ha) and hitting only 0.6% of 1,837 damaged built-up polygons. Adding Sentinel-2 water (`S2_WATER_ONLY` overall F1 = 0.672; `S1+S2` union F1 = 0.698) and scour/urban proxies (`HYBRID_CASCADE`) raised overall accuracy to F1 = 0.726 (IoU = 0.570, Precision = 0.940, κ = 0.602), lifted urban F1 18-fold to 0.585 (cropland F1 = 0.789), and increased damaged-building hit rates 55-fold to 33.0% exact and 46.1% within 30 m.

In Derna, rapid drainage into the sea reduced `S2_WATER_ONLY` recall to 1.8% (F1 = 0.035 vs. EMS; 0.014 vs. UNOSAT PHR). `S1_SAR_ONLY` reached F1 = 0.259 against `EMSR696` and 0.202 against UNOSAT PHR (FAR = 0.600–0.731 from surface wetting). Fusing optical scour/mud and SAR urban disruption (`HYBRID_CASCADE`) improved both precision and recall across every benchmark, raising IoU by 42% against Copernicus EMS (0.149 to 0.211; F1 = 0.348; wadi F1 = 0.405) and by 61% against UNOSAT Pléiades (0.112 to 0.180; F1 = 0.305), while lifting hit rates on 3,979 EMS-graded structures from 12.2% to 15.9% exact and 31.2% within 30 m.

*Table 3. Stratified pixel-level validation metrics (20 m) comparing single-sensor SAR and the multi-sensor hybrid detector against Copernicus EMS and UNOSAT Pléiades benchmarks.*

| Site & Benchmark | Stratum | Model | IoU | F1 | Prec. | Recall | FAR | κ |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Maiduguri (`EMSR753`) | ALL (7,349 ha) | `S1_SAR_ONLY` | 0.254 | 0.405 | 0.946 | 0.258 | 0.054 | 0.281 |
| | | **HYBRID_CASCADE** | **0.570** | **0.726** | **0.940** | **0.592** | **0.060** | **0.602** |
| Maiduguri (`EMSR753`) | URBAN (2,393 ha) | `S1_SAR_ONLY` | 0.017 | 0.033 | 0.949 | 0.017 | 0.051 | 0.022 |
| | | **HYBRID_CASCADE** | **0.413** | **0.585** | **0.891** | **0.435** | **0.109** | **0.472** |
| Maiduguri (`EMSR753`) | CROPLAND (2,753 ha) | `S1_SAR_ONLY` | 0.341 | 0.509 | 0.965 | 0.346 | 0.035 | 0.362 |
| | | **HYBRID_CASCADE** | **0.652** | **0.789** | **0.970** | **0.665** | **0.030** | **0.673** |
| Maiduguri (`EMSR753`) | BARE/VEG (2,176 ha) | `S1_SAR_ONLY` | 0.393 | 0.564 | 0.935 | 0.404 | 0.065 | 0.386 |
| | | **HYBRID_CASCADE** | **0.643** | **0.783** | **0.949** | **0.666** | **0.051** | **0.639** |
| Derna (`EMSR696`) | ALL (624 ha) | `S1_SAR_ONLY` | 0.149 | 0.259 | 0.400 | 0.192 | 0.600 | 0.203 |
| | | **HYBRID_CASCADE** | **0.211** | **0.348** | **0.476** | **0.274** | **0.524** | **0.291** |
| Derna (`EMSR696`) | BARE/WADI (326 ha) | `S1_SAR_ONLY` | 0.179 | 0.304 | 0.374 | 0.257 | 0.626 | 0.252 |
| | | **HYBRID_CASCADE** | **0.254** | **0.405** | **0.450** | **0.368** | **0.550** | **0.355** |
| Derna (`UNOSAT PHR`) | ALL (497 ha) | `S1_SAR_ONLY` | 0.112 | 0.202 | 0.269 | 0.162 | 0.731 | 0.146 |
| | | **HYBRID_CASCADE** | **0.180** | **0.305** | **0.363** | **0.263** | **0.637** | **0.250** |

![Fig. 3. Independent operational validation across Maiduguri (EMSR753) and Derna (EMSR696 and UNOSAT PHR): (a–b) F1-score (bars) and IoU/CSI (circles) by land cover; (c) damaged-building hit rates comparing SAR-only vs. Hybrid Cascade.](../figures/fig3_multisensor_validation_comparison.png)

![Fig. 4. High-resolution (20 m) multi-sensor flood and cascade attribution maps zoomed onto operational mapping corridors: (a) Alau Dam to central Maiduguri with EMSR753 outlines; (b) Abu Mansour and Al-Bilad dams to Derna with EMSR696 and UNOSAT Pléiades outlines.](../figures/fig4_multisensor_cascade_maps.png)

### 4.3 Sub-Basin Hotspots and Exposure Accounting (Stages 2 and 5)

Coupled `PCUFZ` zoning (Fig. 5) highlights strong spatial concentration in Maiduguri and large exposure biases under SAR-only mapping (Fig. 6, Table 4). Across Maiduguri's 22 sub-basins (396,584 Open Buildings v3 structures), the hybrid footprint (216.75 km²; 1,511.7 ha urban; 9,062.0 ha cropland) co-located with 274,091 exposed residents (15,764 in PCUFZ Class 4) and 46,622 exposed buildings (273.3 ha roof area), whereas `S1_SAR_ONLY` estimated just 41,651 residents (6.6× lower) and 1,199 buildings (38.9× lower). Just two contiguous Ngadda sub-basins downstream of Alau Dam (`1121927710` central Maiduguri and `1120740150` downstream peri-urban floodplain) hold 87.4% of exposed residents (239,591) and 85.7% of exposed buildings (39,948).

In Derna, dam-corridor conditioning (*f*<sub>dam</sub> = 0.045–0.075) and urban impact (17.0 ha in `1120033270`) focused tightly along Wadi Derna (2,723 WorldPop exposed residents; 107 in PCUFZ Class 4). Outside the canyon, three flat interior sub-basins (*f*<sub>dam</sub> = 0.000) showed 295.6 km² of SAR desert-wetting anomalies that `CRFCI` coupling prevented from reaching Class 4. Querying Google Open Buildings v3 in Derna returned zero footprints because Libya is excluded from the dataset's coverage mask; structural impact in Derna is therefore anchored to the audited EMS (3,979 graded buildings, 876 destroyed) and UNOSAT Pléiades (2,217 affected structures) inventories.

*Table 4. Priority HydroBASINS Level-12 sub-basin susceptibility, multi-sensor impact, and human/building exposure.*

| `HYBAS_ID` | Site & Role | Area (km²) | CRFCI | *f*<sub>dam</sub> | Hybrid (km²) | Urban (ha) | Pop. (Hyb / SAR) | Bldgs (Hyb / SAR) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `1121927710` | Maiduguri #1 (Core) | 140.1 | 0.532 | 0.369 | 37.23 | 1,192.0 | 193,304 / 23,040 | 33,373 / 590 |
| `1120740150` | Maiduguri #2 (Downstream) | 133.9 | 0.507 | 0.275 | 68.36 | 161.4 | 46,287 / 12,188 | 6,575 / 470 |
| `1120743680` | Maiduguri #3 (West Urban) | 16.4 | 0.480 | 0.210 | 1.67 | 59.9 | 11,671 / 252 | 2,807 / 10 |
| **All 22** | **Maiduguri Basin Total** | **2,886.7** | **0.491** | **—** | **216.75** | **1,511.7** | **274,091 / 41,651** | **46,622 / 1,199** |
| `1120033270` | Derna Coastal Fan | 138.4 | 0.263 | 0.045 | 28.85 | 17.0 | 349 / 302 | *0 (OBv3 gap)* |
| `1120033280` | Wadi Derna Dam Reach | 75.3 | 0.242 | 0.075 | 5.10 | 3.1 | 83 / 71 | *0 (OBv3 gap)* |
| **All 10** | **Derna Basin Total** | **1,587.7** | **0.285** | **—** | **420.48*** | **29.4** | **2,723 / 2,392** | *EMS: 3,979* |

*Note: Derna basin total includes ~295.6 km² of rain-wetted arid plateau SAR anomalies in non-dam sub-basins (f<sub>dam</sub> = 0.000); inside EMSR696 AOI, Hybrid extent is 3.59 km² vs. 6.24 km² EMS reference.

![Fig. 5. Potential Cascading Urban Flood Hazard Zones (PCUFZ, 30 m) across (a) Maiduguri and (b) Wadi Derna, highlighting priority HydroBASINS L12 sub-basins and verified dam breach sites.](../figures/fig5_pcufz_hazard_and_hotspots.png)

![Fig. 6. Sub-basin hotspot concentration and exposure accounting: (a) top-8 Maiduguri HydroBASINS L12 sub-basins; (b) SAR-only underestimation gap (6.6× population, 38.9× buildings) and Derna operational structural benchmarks.](../figures/fig6_subbasin_hotspots_and_exposure.png)

---

## 5. Discussion and Limitations

The comparative results establish three practical design rules for cloud-based hazard informatics in semi-arid Africa. First, the ~83× CHIRPS underestimation of Storm Daniel in Libya confirms that automated pipelines should pair long-term CHIRPS climatologies with sub-daily microwave GPM IMERG v07 when covering Mediterranean or transitional arid zones. Second, Sentinel-2 MNDWI reservoir monitoring effectively tracks perennial impoundments like Alau Dam (capturing near-capacity persistence and −37% post-breach drawdown), whereas dry ephemeral detention basins such as Wadi Derna require rainfall-runoff nowcasting and in-situ telemetry for lead time. Third, relying on C-band SAR open-water drops alone in African cities misses >97% of exposed buildings and >84% of exposed residents; fusing SAR urban disruption with Sentinel-2 water and scour layers closes much of that gap in standing urban floods (Maiduguri urban F1 = 0.585) and yields +42% to +61% IoU gains in rapid-recession surges (Derna), though 10–20 m Sentinel imagery retains an absolute ceiling (F1 = 0.348) where sub-meter optical or InSAR coherence data remain necessary for building-level grading.

From a software standpoint, replacing tiled `cumulativeCost` with O(1) pixelwise routing (Eq. 1) and collapsing stratified validation into a single multi-band pass enabled stable 20–30 m regional execution in GEE. Four limitations apply: (1) PCUFZ overlap indicates spatial co-location rather than geotechnical failure causation; (2) intense rain over dry arid plateaus (~296 km² in southern interior Derna) lowers C-band SAR backscatter outside dam corridors; (3) Google Open Buildings v3 excludes Libya, requiring Microsoft Global ML Building Footprints or OpenStreetMap across North Africa; and (4) WorldPop 2020 predates recent urban and IDP growth in Maiduguri, making our 274,091 estimate conservative relative to displacement reports (>400,000). Because the MIT-licensed workflow runs from a single GEE file using public catalog assets, it transfers readily to emerging African events such as the May 2025 Mokwa flash flood in Niger State, Nigeria.

---

## 6. Conclusions

We developed, optimized, and independently validated an open-source, six-stage GEE framework and zero-dependency Python geospatial toolkit for extreme-rainfall and dam-failure urban flood cascades across Maiduguri (Nigeria, 2024) and Derna (Libya, 2023). O(1) pixelwise valley-confined routing cut 30 m export times from multi-hour `cumulativeCost` timeouts to ~1–2 minutes, while single-pass multi-band validation resolved GEE concurrent-aggregation limits. Maiduguri followed monsoonal preconditioning (251.6 mm over 30 days; Alau Reservoir at 19.82 km² before a 37% drawdown), whereas Derna followed an intense sub-daily medicane cloudburst (IMERG 173.8 mm/day, 61.6 mm/hr) missed by CHIRPS (1.4 mm). Multi-sensor fusion raised Maiduguri overall F1 from 0.405 to 0.726, urban F1 18-fold (0.033 to 0.585), and damaged-building capture 55-fold (0.6% to 33.0%, 46.1% within 30 m), correcting 6.6× population and 38.9× building exposure underestimation under SAR-only mapping, while improving rapid-recession Derna IoU by 42% (EMS) and 61% (UNOSAT Pléiades). Two contiguous Ngadda sub-basins (`1121927710`, `1120740150`) contain 87.4% of Maiduguri's exposed population and 85.7% of its exposed buildings, providing clear spatial priorities for dam-safety retrofits and urban flood resilience.

---

## Computer Code Availability

- Name of code: `africa-dam-flood-cascades-gee`
- Developers and contact: Abdulrazak Yahuza (`yahuza.abdulrazak@kadunapolytechnic.edu.ng`), Francis Eneojo Odubi, Fahad Zayyad Rafindadi, and Ismail Muhammed Auwal — Federal University of Technology and Vocational Studies, Kaduna (formerly Kaduna Polytechnic) and Bayero University Kano, Nigeria
- Year first available: 2026
- Hardware/software requirements: Standard desktop with internet access; Google Earth Engine browser Code Editor (`gee/africa_dam_flood_cascades_pipeline.js`) and Python 3.10+ (standard library + Linux `libtiff`/`librsvg`/`libcairo`, zero `pip` packages)
- Program language & size: JavaScript and Python 3; 4,092 lines (~200 KB: 1,128 lines GEE + 2,964 lines Python)
- License & repository: MIT License; https://github.com/abdullyahuza/africa-dam-flood-cascades-gee

## Data Availability, Authorship, and Competing Interests

All satellite, terrain, hydrological, and exposure datasets are publicly hosted in the GEE Data Catalog; validation vectors are available from Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT/HDX (`FL20230912LBY`, `FL20240902NGA`). Exported CSV summaries and audit reports are archived in the GitHub repository. **CRediT authorship contribution statement:** **Abdulrazak Yahuza:** Conceptualization, Methodology, Software, Formal analysis, Visualization, Writing – original draft. **Francis Eneojo Odubi:** Methodology, Validation, Data curation, Writing – review & editing. **Fahad Zayyad Rafindadi:** Validation, Investigation, Formal analysis, Writing – review & editing. **Ismail Muhammed Auwal:** Supervision, Methodology, Validation, Writing – review & editing. **Competing interests:** The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

---

## References

- Boulange, J., Hanasaki, N., Yamazaki, D., & Pokhrel, Y. (2021). Role of dams in reducing global flood exposure under climate change. *Nature Communications*, 12(1), 417. https://doi.org/10.1038/s41467-020-20704-0
- Chini, M., Pelich, R., Pulvirenti, L., Pierdicca, N., Hostache, R., & Matgen, P. (2019). Sentinel-1 InSAR coherence to detect floodwater in urban areas. *Remote Sensing*, 11(2), 107. https://doi.org/10.3390/rs11020107
- Copernicus EMS. (2023). *EMSR696: Flood in Libya — AOI01 Derna Grading Product*. European Commission, JRC. https://mapping.emergency.copernicus.eu/activations/EMSR696
- Copernicus EMS. (2024). *EMSR753: Flood in Borno, Nigeria — AOI01 Maiduguri Grading Monitoring 01*. European Commission, JRC. https://mapping.emergency.copernicus.eu/activations/EMSR753
- DeVries, B., Huang, C., Armston, J., Huang, W., Jones, J. W., & Lang, M. W. (2020). Rapid and robust monitoring of flood events using Sentinel-1 and Landsat data on Google Earth Engine. *Remote Sensing of Environment*, 240, 111664. https://doi.org/10.1016/j.rse.2020.111664
- Funk, C., et al. (2015). The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. *Scientific Data*, 2, 150066. https://doi.org/10.1038/sdata.2015.66
- Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., & Moore, R. (2017). Google Earth Engine: Planetary-scale geospatial analysis for everyone. *Remote Sensing of Environment*, 202, 18–27. https://doi.org/10.1016/j.rse.2017.06.031
- Huffman, G. J., Stocker, E. F., Bolvin, D. T., Nelkin, E. J., & Tan, J. (2023). *GPM IMERG Final Precipitation L3 Half Hourly 0.1 degree V07*. NASA GES DISC.
- Lehner, B., & Grill, G. (2013). Global river hydrography and network routing. *Hydrological Processes*, 27(15), 2171–2186. https://doi.org/10.1002/hyp.9740
- Mason, D. C., Giustarini, L., Garcia-Pintado, J., & Cloke, H. L. (2014). Detection of flooded urban areas in high resolution SAR images using double scattering. *Int. J. Appl. Earth Obs. Geoinf.*, 28, 150–159. https://doi.org/10.1016/j.jag.2013.12.002
- OCHA. (2024). *Nigeria: Borno State Floods Flash Update (September 2024)*. United Nations OCHA.
- Pekel, J.-F., Cottam, A., Gorelick, N., & Belward, A. S. (2016). High-resolution mapping of global surface water and its long-term changes. *Nature*, 540(7633), 418–422. https://doi.org/10.1038/nature20584
- Sirko, W., et al. (2021). Continental-scale building detection from high resolution satellite imagery. *arXiv preprint arXiv:2107.12283*.
- Tatem, A. J. (2017). WorldPop, open data for spatial demography. *Scientific Data*, 4, 170004. https://doi.org/10.1038/sdata.2017.4
- Tellman, B., et al. (2021). Satellite imaging reveals increased proportion of population exposed to floods. *Nature*, 596(7870), 80–86. https://doi.org/10.1038/s41586-021-03695-w
- Twele, A., Cao, W., Plank, S., & Martinis, S. (2016). Sentinel-1-based flood mapping: A fully automated processing chain. *Int. J. Remote Sens.*, 37(13), 2990–3004. https://doi.org/10.1080/01431161.2016.1192304
- UNOSAT. (2023). *FL20230912LBY: Flood Impact Assessment in Derna City and Dams, Libya*. UNITAR-UNOSAT / HDX.
- Xu, H. (2006). Modification of normalised difference water index (NDWI) to enhance open water features. *Int. J. Remote Sens.*, 27(14), 3025–3033. https://doi.org/10.1080/01431160600589179
- Yamazaki, D., Ikeshima, D., Sosa, J., Bates, P. D., Allen, G. H., & Pavelsky, T. M. (2019). MERIT Hydro: A high-resolution global hydrography map. *Water Resources Research*, 55(6), 5053–5073. https://doi.org/10.1029/2019WR024873
- Zachariah, M., et al. (2023). *Interplay of climate change-exacerbated rainfall, exposure and vulnerability in the Mediterranean region*. World Weather Attribution.
- Zanaga, D., et al. (2022). *ESA WorldCover 10 m 2021 v200*. Zenodo. https://doi.org/10.5281/zenodo.7254221
- Zscheischler, J., et al. (2018). Future climate risk from compound events. *Nature Climate Change*, 8(6), 469–477. https://doi.org/10.1038/s41558-018-0156-3
