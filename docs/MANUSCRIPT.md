# Comparative Cloud-Based Assessment of Extreme-Rainfall and Dam-Failure Cascading Urban Flood Hazards in Semi-Arid Africa: Maiduguri (Nigeria, 2024) and Derna (Libya, 2023)

**Target Journal:** *International Journal of Disaster Risk Reduction* (Elsevier, Q1) / *Natural Hazards* / *Remote Sensing of Environment*

---

## Abstract

Semi-arid African watersheds are increasingly vulnerable to compound hydro-infrastructure cascades in which extreme precipitation interacts with aging earthen or rockfill dams to generate catastrophic downstream urban flooding. Despite rapid adoption of cloud-based Earth observation workflows, single-sensor synthetic aperture radar (SAR) flood mapping suffers severe omission in dense built-up environments due to double-bounce scattering and underperforms during high-velocity flash floods that recede prior to satellite overpasses. Here, we present a reproducible, six-stage Google Earth Engine (GEE) comparative framework evaluating two landmark African dam-failure cascading flood disasters across contrasting climatic and geomorphic regimes: the **10 September 2024 Alau Dam breach in Maiduguri, Nigeria** (low-relief Sahelian alluvial basin; 22 HydroBASINS Level-12 sub-basins, 2,886.7 km²) and the **10–11 September 2023 Storm Daniel twin-dam collapse in Derna, Libya** (steep karstic Mediterranean wadi; 10 HydroBASINS Level-12 sub-basins, 1,587.7 km²). The pipeline couples CHIRPS Daily and GPM IMERG v07 precipitation anomaly diagnostics, multi-year (2020–2024) Sentinel-2 MNDWI pre-breach reservoir monitoring, a 30 m Catchment Runoff and Flash-Flood Conditioning Index (CRFCI), orbit-separated Sentinel-1 SAR backscatter-change and urban disruption detection, and Sentinel-2 optical water, turbidity, and scour indices, validated independently against operational Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) crisis footprints.

Stage 1 diagnostics reveal starkly divergent preconditioning mechanisms: Maiduguri experienced prolonged monsoonal saturation (251.6 mm 30-day CHIRPS mean; 144% of 2001–2023 normal) with Alau Reservoir sustained near capacity (19.8 km² in July 2024 before dropping to 12.5 km² post-breach), whereas Derna's dry ephemeral Wadi Derna impoundment (0.000 km² pre-event) was struck by an intense sub-daily medicane cloudburst (GPM IMERG peak 173.8 mm/day and 61.6 mm/hr—4× Maiduguri's peak rate), which CHIRPS Daily severely underestimated (1.4 mm event mean). Audited validation footprints confirm that 100.0% of Maiduguri's Copernicus EMS extent (73.52 km²) comprised persistent standing water, whereas 96.6% of Derna's footprint (6.24 km²) consisted of receded flood traces. Consequently, standard Sentinel-1 SAR open-water mapping achieved an urban F1-score of just 0.033 (IoU = 0.017; 1.7% recall; 0.6% damaged-building hit rate) in Maiduguri, underestimating exposed residents by 6.6× (41,651 vs. 274,091) and exposed Google Open Buildings v3 structures by 38.9× (1,199 vs. 46,622). Fusing orbit-separated SAR with Sentinel-2 water, scour, and urban disruption layers raised Maiduguri's overall accuracy to F1 = 0.726 (IoU = 0.570, Precision = 0.940, Cohen's κ = 0.602), increased urban F1 18-fold to 0.585 (cropland F1 = 0.789), and boosted damaged-building hit rates 55-fold (33.0% exact; 46.1% within 30 m). In rapid-recession Derna, where optical water-only recall collapsed to 1.8%, the hybrid framework still improved IoU by +42% against Copernicus EMS (0.149 to 0.211; F1 = 0.348) and +61% against UNOSAT Pléiades (0.112 to 0.180; F1 = 0.305), raising damaged-building capture to 31.2% within 30 m. Sub-basin hotspot zoning reveals extreme spatial concentration in Maiduguri, where two contiguous Ngadda sub-basins (`HYBAS_ID 1121927710` and `1120740150`) account for 87.4% of exposed residents (239,591) and 85.7% of exposed buildings (39,948). Our open GEE framework demonstrates why semi-arid dam-cascade risk assessments require sub-daily microwave precipitation, multi-sensor optical–SAR fusion, and explicit accounting of regional open-data coverage gaps (notably the exclusion of Libya from Google Open Buildings v3).

**Keywords:** Cascading flood hazards; Dam failure; Google Earth Engine; Sentinel-1 SAR; Sentinel-2; HydroBASINS; Maiduguri; Derna; Semi-arid Africa

---

## 1. Introduction

Compound hydro-meteorological and infrastructure disasters represent an escalating threat to urban populations across semi-arid Africa, where rapid informal floodplain urbanization intersects with aging water-retention infrastructure and intensifying rainfall extremes (IPCC, 2021; Tellman et al., 2021; Zscheischler et al., 2018). Unlike purely pluvial or gradual riverine floods, **dam-failure cascading floods** transform multi-day catchment precipitation or intense convective cloudbursts into abrupt, high-energy releases that overwhelm downstream drainage networks, bridges, hospitals, and residential corridors within hours (Boulange et al., 2021; Fluixá-Sanmartín et al., 2018). Two catastrophic events separated by exactly one year exemplify the contrasting physical and observational challenges of dam-cascade disasters across semi-arid Africa:

1. **Maiduguri, Borno State, Nigeria (10 September 2024):** Following weeks of above-normal West African Monsoon rainfall across the Ngadda River catchment (Lake Chad Basin), structural failure and spillway/embankment breaching at the **Alau Dam** (~20 km southeast of central Maiduguri) inundated dense urban districts, internally displaced person (IDP) camps, markets, and major transport arteries, displacing hundreds of thousands of residents (Copernicus EMS, 2024; OCHA, 2024).
2. **Derna, Cyrenaica, Libya (10–11 September 2023):** Mediterranean **Storm Daniel** (a hybrid subtropical medicane) delivered extreme convective rainfall over the steep, incised karstic Wadi Derna watershed, triggering the sequential overnight collapse of the **Abu Mansour (upper)** and **Al-Bilad (lower)** rockfill-earthen dams and propelling a debris-laden surge through central Derna into the Mediterranean Sea (Copernicus EMS, 2023; UNOSAT, 2023; Zachariah et al., 2023).

Cloud-computing Earth observation platforms such as **Google Earth Engine (GEE)** enable rapid, repeatable multi-sensor hazard mapping at continental scale without proprietary software or local high-performance computing infrastructure (Gorelick et al., 2017; DeVries et al., 2020). However, comparative evaluations of GEE-based flood pipelines across contrasting semi-arid African flow regimes remain rare, leaving three critical operational and scientific gaps unresolved:

- **Hydrometeorological & Pre-Breach Monitoring Blind Spots:** Operational drought and flood warning systems across Africa frequently rely on infrared-calibrated rainfall products such as CHIRPS Daily (Funk et al., 2015), yet their skill relative to multi-satellite microwave products (GPM IMERG v07; Huffman et al., 2023) during coastal Mediterranean medicanes versus Sahelian monsoons—and their integration with optical pre-breach reservoir monitoring (Sentinel-2 MNDWI; Xu, 2006)—has rarely been tested side-by-side in dam-failure cascades.
- **Contrasting Urban and Rapid-Recession Sensor Failures:** Standard C-band Sentinel-1 SAR amplitude-drop thresholding excels over flat, open agricultural floodplains (Twele et al., 2016) but suffers severe omission inside dense urban matrices where specular water–wall double-bounce maintains or elevates backscatter (Mason et al., 2014; Chini et al., 2019). Conversely, in steep coastal wadis such as Derna, floodwaters drain into the sea within hours, leaving mud deposition, scoured channels, and structural rubble rather than standing water—causing both SAR and optical open-water indices to fail unless supplemented by scour, turbidity, and urban backscatter-disruption proxies.
- **Exposure Underestimation & Open-Data Coverage Asymmetries:** Translating satellite flood footprints into actionable disaster risk reduction (DRR) metrics requires intersecting hazard zones with sub-basin hydrology (HydroBASINS; Lehner & Grill, 2013), gridded population (WorldPop; Tatem, 2017), and building footprints (Google Open Buildings v3; Sirko et al., 2021). Quantifying how urban SAR omission propagates into human and structural exposure estimates—and documenting geographic coverage gaps in global open building inventories—is vital for humanitarian responders.

To address these gaps, this study develops and validates an open, single-script, six-stage GEE framework comparing Maiduguri (2024) and Derna (2023) against independent operational vector maps from Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT (`FL20230912LBY`). Specifically, we investigate three research questions:
1. **Trigger and Preconditioning:** How did event and antecedent precipitation anomalies (CHIRPS vs. GPM IMERG v07) and pre-breach Sentinel-2 MNDWI reservoir surface-area dynamics differ between the Alau Dam (2024) and Wadi Derna (2023) cascades?
2. **Multi-Sensor Detection Across Flow Regimes:** To what extent does fusing orbit-separated Sentinel-1 SAR (open-water + urban backscatter disruption) with Sentinel-2 optical water, mud/turbidity, and scour indices close the urban and rapid-recession validation gap across land-cover strata?
3. **Sub-Basin Cascading Hotspots and Exposure:** How strongly do coupled Potential Cascading Urban Flood Hazard Zones (PCUFZ) concentrate human and structural exposure across HydroBASINS Level-12 sub-basins, and by what factor does single-sensor SAR underestimate urban exposure?

In keeping with rigorous remote-sensing epistemology, our spatial overlap analysis adopts a **strict non-causality framing**: satellite observations quantify co-located hydrometeorological anomalies, reservoir surface changes, watershed conditioning, and downstream flood/damage footprints, while structural engineering root causes of dam failures are cited strictly from official assessments.

---

## 2. Study Areas and Data

### 2.1 Contrasting Semi-Arid African Dam-Cascade Regimes

Study-area extents were delineated hydrologically using **WWF HydroSHEDS HydroBASINS Level-12** (`WWF/HydroSHEDS/v1/Basins/hybas_12`), selecting all sub-basins whose centroids or boundaries intersect the refined upstream-to-downstream catchment corridors, verified dam locations, and operational Copernicus EMS validation AOIs (**Figure 1**, **Table 1**).

- **Maiduguri / Ngadda River Basin, Nigeria (`NGA_MAIDUGURI_2024`):** Encompasses 22 HydroBASINS Level-12 sub-basins spanning 2,886.7 km² across the semi-arid Sahelian Lake Chad endorheic basin (12.98°–13.45° E, 11.50°–11.98° N). The low-relief alluvial Ngadda River flows northwest from **Alau Dam** (verified breach center: 13.2791° E, 11.7229° N, audited directly from Copernicus EMS `EMSR753_AOI01_GRA_MONIT01_facilitiesL_v1`) directly through metropolitan Maiduguri (~1.15 million inhabitants across the 22-basin AOI; WorldPop 2020). Alau Dam impounds a broad shallow reservoir (~15–25 km² seasonal surface area) designed for urban water supply and irrigation.
- **Wadi Derna Basin and Derna City, Libya (`LBY_DERNA_2023`):** Encompasses 10 HydroBASINS Level-12 sub-basins totaling 1,587.7 km² across the steep, karstic Jabal al-Akhdar escarpment draining north into the Mediterranean Sea (22.38°–22.74° E, 32.52°–32.82° N; 62,901 inhabitants). Two flood-retention rockfill dams—**Abu Mansour Dam (upper)** at 22.5771° E, 32.6594° N (~13 km upstream) and **Al-Bilad Dam (lower)** at 22.6314° E, 32.7531° N (~1 km upstream of central Derna, both coordinates verified from `EMSR696_AOI01_GRA_PRODUCT_facilitiesA/L_v1`)—guarded the narrow incised canyon terminating at Derna's densely built alluvial fan.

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

### 2.2 Cloud-Native GEE Datasets and Audited Validation Benchmarks

All Earth observation, topographic, hydrologic, land-cover, and exposure datasets were accessed natively in GEE: CHIRPS Daily v2.0 (`UCSB-CHG/CHIRPS/DAILY`, ~5.5 km), GPM IMERG Final v07 (`NASA/GPM_L3/IMERG_V07`, ~11 km, 30-min cadence), Sentinel-1 IW GRD dual-pol VV/VH (`COPERNICUS/S1_GRD`, 10 m), Sentinel-2 SR Harmonized (`COPERNICUS/S2_SR_HARMONIZED`, 10–20 m), Copernicus DEM GLO-30 (`COPERNICUS/DEM/GLO30`, 30 m), MERIT Hydro v1.0.1 (`MERIT/Hydro/v1_0_1`, 90 m), ESA WorldCover v200 (`ESA/WorldCover/v200`, 10 m), JRC Global Surface Water v1.4 (`JRC/GSW1_4/GlobalSurfaceWater`, 30 m), OpenLandMap USDA Soil Texture (`OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02`, 250 m), WorldPop 2020 (`WorldPop/GP/100m/pop`, 100 m), and Google Open Buildings v3 (`GOOGLE/Research/open-buildings/v3/polygons`, confidence ≥ 0.75).

Independent validation shapefiles were downloaded programmatically via the Copernicus EMS Rapid Mapping Dashboard API (`EMSR753` initial + `MONIT01`; `EMSR696` AOI01 Derna) and the Humanitarian Data Exchange / UNOSAT catalog (`FL20230912LBY`, `FL20240902NGA`), audited for coordinate reference system (`EPSG:4326`), geometry integrity, and attribute schemas via a zero-dependency Python verification script, and uploaded as GEE Table Assets. Critically, our pre-analysis audit revealed two vital dataset nuances:
1. In Maiduguri, `EMSR753 MONIT01` captured 73.52 km² (`n = 58` polygons, 100.0% classified as `"Flooded area"`) compared to only 16.62 km² in the initial `GRA_PRODUCT` release, while UNOSAT `FL20240902NGA` (`VIIRS_20240905_20240909`) reflected coarse 375 m *pre-breach* (5–9 September) antecedent flooding rather than post-breach urban inundation; therefore `EMSR753 MONIT01` serves as the primary post-breach validation benchmark.
2. In Derna, `EMSR696` (`n = 26` polygons, 6.24 km²) classified **6.03 km² (96.6%) as `"Flood trace"`** and only **0.21 km² (3.4%) as `"Flooded area"`**, directly corroborating rapid oceanic flood recession and providing an empirical benchmark alongside UNOSAT's 13 September 2023 Pléiades flood extent (4.96 km²; 2,217 affected structures).

![Figure 1. Study areas and coupled Catchment Runoff-Flood Conditioning Index (CRFCI, 30 m) across (a) Maiduguri / Ngadda River Basin, Nigeria (22 HydroBASINS L12) and (b) Wadi Derna Basin & Coast, Libya (10 HydroBASINS L12), with verified dam breach locations and Copernicus EMS validation AOIs.](../figures/fig1_study_areas_and_susceptibility.png)

---

## 3. Methodology

The comparative framework is implemented as a single, modular, self-contained GEE JavaScript pipeline (`gee/africa_dam_flood_cascades_pipeline.js`) structured into six sequential analytical stages (Stages 0–6) with strict Float32/Byte memory discipline and zero external module dependencies.

### 3.1 Stage 1: Hydrometeorological Triggers and Pre-Breach Reservoir Dynamics

To disentangle slow monsoonal preconditioning from extreme convective triggers, we computed event-window, 1-day peak, 3-day, 7-day, and 30-day cumulative rainfall from CHIRPS Daily v2.0 alongside standardized anomalies ($z$-scores and percentage of normal) relative to same-calendar-window climatologies (2001–2023 for Maiduguri; 2001–2022 for Derna, using a 1.0 mm standard-deviation floor in arid pixels). Sub-daily storm intensity (peak 30-min rain rate in mm/hr, peak 48-hr total, and daily basin means/maxima) was quantified from GPM IMERG v07 (`precipitation` × 0.5 hr per half-hourly granule).

To monitor pre-failure storage dynamics and post-breach drawdown, Sentinel-2 SR Harmonized scenes (`CLOUDY_PIXEL_PERCENTAGE < 60%`) were cloud- and shadow-masked via Scene Classification Layer (`SCL`, excluding classes 0, 1, 3, 8, 9, 10, 11) and `QA60` bits, and aggregated into monthly (2020–2024) and bi-weekly (±6 months around failure) median composites within verified impoundment boxes (`Alau Reservoir`: 13.220°–13.335° E, 11.635°–11.735° N; `Abu Mansour Wadi`: 22.545°–22.605° E, 32.625°–32.670° N). Surface water area (km²) was extracted using both `MNDWI > 0.0` (capturing turbid semi-arid reservoir margins) and a strict open-water threshold (`MNDWI > 0.10` and `NDWI > -0.05`), retaining only windows with clear-sky valid coverage ≥ 65–70%.

### 3.2 Stage 2: Catchment Runoff and Flash-Flood Conditioning Index (CRFCI)

A 30 m **Catchment Runoff and Flash-Flood Conditioning Index (CRFCI)** was constructed using fixed physical domain bounds `[0, 1]` across both watersheds to preserve direct cross-basin comparability:
1. **Floodplain Elevation (`f_hand`, weight 0.24):** Inverse-normalized MERIT Hydro Height Above Nearest Drainage (`HAND` in `[0, 15 m]`).
2. **Hydro-Geomorphic Convergence and Flow Energy (`f_convergence`, weight 0.18):** Blended Topographic Wetness Index ($\text{TWI} = \ln(a / \tan\beta)$, capturing low-relief alluvial ponding) and Stream Power Index ($\text{SPI} = \ln(a \tan\beta + 1)$, capturing steep canyon erosive surge energy), derived from Copernicus DEM GLO-30 (with explicit native 30 m projection assigned prior to `ee.Terrain.slope`) and MERIT Hydro upstream drainage area (`upa`).
3. **Downstream Dam-Corridor Proximity (`f_dam_corridor`, weight 0.20):** An O(1) pixelwise hydrologically confined downstream decay factor combining minimum metric distance $d_{\min}$ from verified dam breach coordinates, an upstream elevation gate ($\mathbf{1}_{z \le z_{\text{dam}} + 5}$), and valley-floor `HAND` confinement:
   $$f_{\text{dam\_corridor}} = \mathbf{1}_{z \le z_{\text{dam}}+5} \cdot \frac{\exp(-d_{\min} / L_{\text{decay}})}{1 + \text{HAND} / 8}$$
   with $L_{\text{decay}} = 18\text{ km}$ for Maiduguri and $10\text{ km}$ for Derna. This analytical formulation preserves valley-floor routing behavior while avoiding the multi-hour per-tile memory bottlenecks observed with 50 km `cumulativeCost` solvers in 30 m GEE exports.
4. **Surface Runoff Potential (`f_runoff_cover`, weight 0.14):** Curve-Number-inspired remapping of 10 m ESA WorldCover v200 classes (built-up = 0.95, water = 0.90, bare/sparse = 0.78, cropland = 0.55, grass/shrub = 0.45, trees = 0.25).
5. **Soil Infiltration Impedance (`f_soil_runoff`, weight 0.09):** Remapped OpenLandMap 0 cm USDA soil texture classes (clay = 0.95 to sand = 0.20).
6. **Event Rainfall Trigger (`f_rain_trigger`, weight 0.15):** Normalized Stage 1 CHIRPS anomaly ($z \in [0, 5]$).

Both static geomorphic (`crfci_static`) and coupled (`crfci_coupled`) indices were generated and classified into four physical conditioning classes (Low `< 0.35`, Moderate `0.35–0.55`, High `0.55–0.72`, Very High `≥ 0.72`).

### 3.3 Stage 3: Multi-Sensor Flood, Scour, and Urban Disruption Detection

To diagnose sensor-specific failure modes across contrasting flow regimes, four distinct binary detection layers were computed and fused:
1. **Orbit-Separated Sentinel-1 SAR Open Water (`flood_sar_only`):** Ascending and descending IW GRD passes were processed strictly separately (temporal median pre-event vs. event minimum backscatter, speckle-filtered once on temporal composites with a 30 m circle median in Float32) to prevent viewing-geometry artifacts. Open water was detected via calibrated fixed thresholds ($\Delta\text{VH} \le -2.5\text{ dB}$ & $\text{VH}_{\text{post}} \le -18\text{ dB}$, or $\Delta\text{VV} \le -2.5\text{ dB}$ & $\text{VV}_{\text{post}} \le -14\text{ dB}$) combined with a bounded-Otsu threshold on $\Delta\text{VH}$ clamped to $[-5.5, -1.8]\text{ dB}$, masked for permanent water (JRC GSW occurrence ≥ 80% or seasonality ≥ 10 months), steep slopes ($\ge 15^\circ$), and upland `HAND` ($> 15\text{ m}$ Maiduguri; $> 25\text{ m}$ Derna), followed by 3×3 morphological opening.
2. **SAR Urban Backscatter-Disruption Proxy (`impact_sar_urban`):** Inside low-HAND ESA WorldCover built-up pixels (class 50), we computed the standardized absolute backscatter deviation relative to pre-event temporal standard deviation:
   $$Z_{\text{urban}} = \max\!\left(\frac{|\text{VV}_{\text{post}} - \text{VV}_{\text{pre}}|}{\max(\sigma_{\text{VV}}, 0.75)},\;\frac{|\text{VH}_{\text{post}} - \text{VH}_{\text{pre}}|}{\max(\sigma_{\text{VH}}, 0.75)}\right)$$
   flagging pixels with $Z_{\text{urban}} \ge 2.5$ and $|\Delta\sigma^0| \ge 2.0\text{ dB}$ to capture both urban flood double-bounce amplification and catastrophic building-collapse backscatter drops.
3. **Sentinel-2 Optical Open/Turbid Water (`flood_s2_water`):** Pixels within the valid flood domain exhibiting $\Delta\text{MNDWI} \ge 0.20$ and $\text{MNDWI}_{\text{post}} \ge -0.05$ between cloud-masked pre-event median and post-event `MNDWI` quality-mosaic composites.
4. **Sentinel-2 Rapid-Recession Scour, Mud, and Urban Surface Change (`impact_s2_scour_mud`):** Strictly gated to the low-HAND valley corridor (`HAND ≤ 10 m` Maiduguri; `≤ 22 m` Derna; slope `< 22°`), capturing vegetation stripping ($\Delta\text{NDVI} \le -0.18$ and $\Delta\text{BSI} \ge 0.08$), fresh silt/mud deposition ($\Delta\text{NDTI} \ge 0.06$ and 6-band Euclidean spectral change $\ge 0.14$), and urban surface alteration (spectral change $\ge 0.16$ with $\Delta\text{BSI} \ge 0.05$ or $\Delta\text{MNDWI} \ge 0.10$).

The fused **Multi-Sensor Hybrid Cascade Footprint (`cascade_hybrid_footprint`)** represents the union of all four layers, accompanied by a categorical attribution raster (`cascade_source_code`: 1 = SAR only, 2 = S2 water only, 3 = SAR + S2 agreement, 4 = scour/mud/urban proxy).

### 3.4 Stages 4–5: Stratified Independent Validation, PCUFZ Zoning, and Exposure

All four detection configurations (`S1_SAR_ONLY`, `S2_WATER_ONLY`, `S1_S2_WATER_UNION`, and `HYBRID_CASCADE`) were evaluated strictly inside the official Copernicus EMS operational mapping AOIs (`EMSR753` and `EMSR696`, plus `UNOSAT PHR` for Derna) at 20 m scale using a single-pass multi-band confusion-matrix reduction (eliminating GEE concurrent-aggregation bottlenecks). We computed Intersection-over-Union (IoU/CSI), F1-score, Precision, Recall (POD), False Alarm Ratio (FAR), Overall Accuracy, and Cohen's $\kappa$, stratified across `ALL`, `URBAN` (WorldCover 50), `CROPLAND` (40), and `BARE_WADI_VEG` (10, 20, 30, 60). In addition, operational damaged-building hit rates were quantified across all 1,837 `EMSR753` built-up polygons in Maiduguri and 3,979 `EMSR696` building points in Derna (both exact-pixel overlap and 30 m neighborhood capture).

Finally, Stage 5 combined `crfci_coupled` and `cascade_hybrid_footprint` into a four-class **Potential Cascading Urban Flood Hazard Zone (`PCUFZ`)** map—Class 1 (Low), Class 2 (Moderate: high susceptibility without impact, or low susceptibility with isolated impact), Class 3 (High: `0.35 ≤ CRFCI < 0.65` with impact), and Class 4 (Very High Cascading Hotspot: `CRFCI ≥ 0.65` with impact)—and aggregated WorldPop 2020 population, ESA WorldCover impacted hectares, and Google Open Buildings v3 counts/areas per HydroBASINS Level-12 sub-basin.

---

## 4. Results

### 4.1 Divergent Rainfall Triggers and Pre-Breach Reservoir Dynamics (Stage 1)

Stage 1 diagnostics demonstrate fundamentally different hydrometeorological and storage pathways preceding the two dam failures (**Figure 2**, **Table 2**):

- **Maiduguri (Monsoonal Preconditioning + Sustained Reservoir Storage):** Between 1 August and 14 September 2024, the 22-sub-basin Ngadda catchment received sustained monsoonal rainfall averaging **251.6 mm over the 30 days ending 10 September** (`max = 275.5 mm`, standardized anomaly $z = +1.14$ to $+1.33$), including **91.0 mm during the 1–14 September event window** (**144% of the 2001–2023 climatological mean**; $z = +1.20$, `max = +1.54`). GPM IMERG v07 agreed closely on event magnitude (77.3 mm mean, 104.0 mm max), with peak daily rainfall occurring on 2 September 2024 (26.4 mm basin mean; peak 30-min rate **15.4 mm/hr**). Multi-year Sentinel-2 MNDWI monitoring (2020–2024) shows Alau Reservoir consistently fluctuating between ~12–25 km² seasonally and swelling back to near-capacity (**19.82 km²** in late July 2024) prior to the 10 September breach, followed by a pronounced **post-breach drawdown to 12.47 km²** by late October–early November 2024 (a **37% surface-area loss** relative to pre-breach July storage) before partial dry-season stabilization (~17.1 km²).
- **Derna (Sub-Daily Medicane Cloudburst + Ephemeral Impoundment):** In stark contrast, the 10-sub-basin Wadi Derna catchment experienced negligible antecedent moisture and an essentially **dry upstream Abu Mansour impoundment (`0.000 km²` across all 12 pre-event bi-weekly Sentinel-2 windows from March to early September 2023)**. On 10 September 2023, GPM IMERG v07 recorded an extreme convective cloudburst averaging **90.6 mm across the basin in 24 hours**, with localized grid maxima reaching **173.8 mm/day** and peak sub-daily rain rates of **61.6 mm/hr** (**4.0× higher than Maiduguri's peak intensity**), bringing the 9–12 September storm total to **116.0 mm mean (`max = 154.1 mm`)**. Immediately post-collapse (11–26 September), only **0.059 km²** of transient ponding remained inside the Abu Mansour basin before vanishing back to `0.000 km²` by October.
- **Critical Rainfall Product Discrepancy:** While CHIRPS Daily tracked Maiduguri's Sahelian monsoon reliably (91.0 mm vs. IMERG 77.3 mm), **CHIRPS severely missed Storm Daniel over coastal Cyrenaica**, recording just **1.4 mm mean (`max = 3.4 mm`)** versus IMERG's **116.0 mm mean (`max = 154.1 mm`)**—an ~83× underestimation attributable to sparse real-time gauge assimilation and infrared cold-cloud-duration calibration biases in warm-core Mediterranean medicanes.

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

Independent validation against Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) quantitatively confirms both the **urban SAR double-bounce blind spot** in Maiduguri and the **rapid-recession detection ceiling** in Derna (**Figure 3**, **Figure 4**, **Table 3**).

#### Maiduguri (`EMSR753 MONIT01`, 73.52 km² standing floodwater)
- **Single-Sensor SAR Collapse in Urban Areas:** Across the full EMS operational AOI, `S1_SAR_ONLY` achieved high precision (0.946; FAR = 0.054) but low recall (25.8%; IoU = 0.254, F1 = 0.405, $\kappa = 0.281$). Stratification reveals the exact mechanism: while SAR performed moderately over open cropland (F1 = 0.509) and bare/vegetated floodplains (F1 = 0.564), **urban detection collapsed almost completely to F1 = 0.033 (IoU = 0.017, Recall = 1.7%)**, mapping just 42.7 ha of the 2,392.7 ha flooded urban core and capturing only **0.6%** of the 1,837 EMS-mapped damaged built-up polygons.
- **Breakthrough Gains via Multi-Sensor Hybrid Fusion:** Incorporating Sentinel-2 turbid-water mapping (`S2_WATER_ONLY`, overall F1 = 0.672, urban F1 = 0.453), SAR + S2 water fusion (`S1_S2_WATER_UNION`, overall F1 = 0.698), and finally adding Sentinel-2 scour/mud and SAR urban backscatter-disruption proxies (`HYBRID_CASCADE`) elevated **overall Maiduguri performance to F1 = 0.726, IoU = 0.570, Precision = 0.940 (FAR = 0.060), Recall = 59.2%, and $\kappa = 0.602$** (+124% IoU and +79% F1 over SAR-only). Most notably, **urban F1 surged 18-fold from 0.033 to 0.585** (IoU 24× from 0.017 to 0.413; Precision = 0.891), cropland and bare/vegetated strata reached **F1 = 0.789 and 0.783** (Precision 0.970 and 0.949), and the **damaged-building hit rate jumped 55-fold to 33.0% exact overlap and 46.1% within 30 m**.

#### Derna (`EMSR696`, 6.24 km² [96.6% flood trace] & `UNOSAT PHR`, 4.97 km²)
- **Rapid-Recession Ceiling:** Because 96.6% of Wadi Derna's flood wave drained into the Mediterranean Sea prior to post-event Sentinel-1/2 acquisitions, pure optical water detection (`S2_WATER_ONLY`) identified just 13.9 ha (Recall = 1.8%, F1 = 0.035 vs. EMS; F1 = 0.014 vs. UNOSAT PHR). Single-sensor `S1_SAR_ONLY` achieved F1 = 0.259 (IoU = 0.149, Precision = 0.400, Recall = 19.2%) against EMS and F1 = 0.202 (IoU = 0.112) against UNOSAT Pléiades, with elevated false alarms (FAR = 0.600) due to post-storm wetting across karstic wadi surfaces.
- **Consistent Hybrid Gains Across Both Independent Benchmarks:** Adding Sentinel-2 vegetation-stripping/mud/scour and SAR urban disruption proxies (`HYBRID_CASCADE`) simultaneously improved **both precision and recall** across every single stratum and benchmark: overall Copernicus EMS **IoU rose +42% (0.149 → 0.211), F1 rose +34% (0.259 → 0.348), Precision rose (0.400 → 0.476), and $\kappa$ rose (0.203 → 0.291)**, reaching **F1 = 0.405 in wadi/bare corridors and F1 = 0.410 in cropland**. Against independent UNOSAT Pléiades polygons, Hybrid fusion boosted **IoU by +61% (0.112 → 0.180), F1 by +51% (0.202 → 0.305), and $\kappa$ by +71% (0.146 → 0.250)**, while raising capture of Derna's 3,979 EMS-graded damaged/destroyed structures from 12.2% (SAR) to **15.9% exact and 31.2% within 30 m**.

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

Coupling Stage 2 watershed conditioning (`CRFCI`) with Stage 3 multi-sensor footprints (`PCUFZ`, **Figure 5**) reveals sharply structured spatial hazard patterns and massive exposure underestimation when relying solely on SAR (**Figure 6**, **Table 4**):

- **Maiduguri Hotspot Concentration & Exposure Underestimation:** Across the 22 Ngadda sub-basins (1,150,207 total residents; 396,584 Google Open Buildings v3 structures), the hybrid cascade footprint spanned 216.75 km² (1,511.7 ha urban built-up; 9,062.0 ha cropland), co-locating with **274,091 exposed residents** (15,764 in PCUFZ Class 4 Very High Cascading Hotspots) and **46,622 exposed buildings** (273.3 ha total roof area; 3,694 in PCUFZ Class 4). By comparison, `S1_SAR_ONLY` estimated just 41,651 exposed residents and 1,199 exposed buildings—**underestimating urban human exposure by 6.6× and building exposure by 38.9×**. Exposure exhibits extreme sub-basin concentration: just **two contiguous Ngadda sub-basins** immediately downstream of Alau Dam—`HYBAS_ID 1121927710` (central Maiduguri urban core; 140.1 km², `CRFCI = 0.532`, `f_dam = 0.369`, 37.23 km² impacted, **193,304 exposed residents**, **33,373 exposed buildings**, 1,192.0 ha urban flooded) and `HYBAS_ID 1120740150` (downstream peri-urban Ngadda floodplain; 133.9 km², `CRFCI = 0.507`, 68.36 km² impacted, **46,287 exposed residents**, **6,575 exposed buildings**)—concentrate **87.4% of all exposed residents (239,591)** and **85.7% of all exposed buildings (39,948)**.
- **Derna Corridor Focusing, Plateau Artifacts, and Building-Data Gap:** Across Derna's 10 HydroBASINS Level-12 sub-basins (62,901 residents), highest dam-corridor susceptibility (`f_dam = 0.045–0.075`) and urban impact (`17.0 ha` in coastal Derna sub-basin `1120033270`) focused tightly along Wadi Derna (`2,723` WorldPop exposed residents; `107` in PCUFZ Class 4). Outside Wadi Derna, three flat southern interior arid sub-basins (`1121674460`, `1121674940`, `1121675470`, all with `f_dam = 0.000`) exhibited 295.6 km² of SAR backscatter drops caused by Storm Daniel wetting dry desert surfaces—demonstrating why integrating downstream dam-corridor conditioning (`CRFCI` / `PCUFZ`) prevents conflating interior desert wetting with dam-cascade urban risk. Crucially, querying Google Open Buildings v3 across all 10 Derna sub-basins returned **0 footprints** because Libya lies outside the current Google Open Buildings v3 coverage mask; structural exposure in Derna is therefore anchored directly to our audited operational crisis inventories (**3,979 Copernicus EMS graded buildings**, including **876 destroyed**, and **2,217 UNOSAT Pléiades affected structures**).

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

### 5.1 Why Contrasting Semi-Arid Cascades Demand Multi-Sensor, Sub-Daily Architectures

Our comparative analysis demonstrates that no single satellite rainfall product or single flood-mapping sensor generalizes reliably across semi-arid African dam-cascade hazards. First, the **CHIRPS vs. IMERG divergence in Derna** (1.4 mm vs. 116.0 mm mean; 173.8 mm/day max) provides an urgent operational warning: infrared cold-cloud-duration climatologies tuned primarily for tropical convective regimes can completely miss extreme subtropical Mediterranean medicanes when local rain-gauge networks are disrupted. Pairing long-term CHIRPS baselines (valuable for Sahelian seasonal saturation anomalies such as Maiduguri's 251.6 mm 30-day buildup) with sub-daily multi-satellite microwave GPM IMERG v07 is essential for Pan-African early warning.

Second, **pre-breach optical reservoir monitoring** via Sentinel-2 MNDWI proved highly diagnostic in perennial/seasonal reservoirs like Alau Dam—capturing multi-year near-capacity persistence (~19.8 km²) and a clear 37% post-breach surface-area drawdown—while confirming that ephemeral detention basins like Wadi Derna's Abu Mansour dam remain optically dry (`0.000 km²`) until hours before catastrophic overtopping, where only real-time rainfall-runoff nowcasting and structural telemetry can provide lead time.

Third, the **18-fold urban F1 improvement in Maiduguri** (`0.033 → 0.585`) and **55-fold gain in exact damaged-building capture** (`0.6% → 33.0%`) quantify the exact operational cost of relying on single-sensor C-band SAR amplitude-drop methods in African cities. In dense low-rise masonry and corrugated-roof neighborhoods across the Sahel, urban double-bounce geometry masks open-water backscatter drops so severely that SAR-only rapid mapping overlooks >97% of exposed structures and >84% of exposed residents. Conversely, in Derna—where 96.6% of the Copernicus EMS footprint was dry flood trace within 24 hours—Sentinel-2 water indices collapsed (`F1 = 0.035`), yet adding low-HAND optical scour, turbidity, and SAR urban backscatter-disruption proxies yielded consistent +42% to +61% IoU gains across both Copernicus EMS and UNOSAT Pléiades benchmarks. Nevertheless, Derna's modest absolute ceiling (`F1 = 0.348`) underscores an irreducible physical limitation of medium-resolution (10–20 m) Sentinel imagery during rapid-recession urban surges: sub-meter optical change detection (e.g., Pléiades/Maxar) or interferometric SAR coherence (InSAR, not yet natively archived in GEE) remains indispensable for building-level damage grading in steep flash-flood corridors.

### 5.2 Implications for Risk-Informed Urban Planning and Dam Safety in Semi-Arid Africa

From a disaster risk reduction perspective, our HydroBASINS hotspot analysis highlights two actionable policy priorities:
1. **Hyper-Localized Exposure Demands Corridor-Targeted Resilience:** In Maiduguri, nearly nine-tenths of exposed residents (239,591) and buildings (39,948) sit inside just two HydroBASINS Level-12 sub-basins (`1121927710` and `1120740150`) spanning 274 km² directly along the Ngadda floodplain downstream of Alau Dam. Concentrating structural levee rehabilitation, spillway modernization, early-warning sirens, and floodplain zoning enforcement within these two priority sub-basins offers exceptionally high risk-reduction leverage per dollar invested.
2. **Closing Open Exposure Data Gaps Across North Africa:** Google Open Buildings v3 enabled automated, high-confidence exposure accounting for 396,584 structures across Maiduguri in minutes inside GEE, yet returned **zero features in Libya** due to dataset geographic boundaries. Until open AI building inventories achieve complete Pan-African coverage (including North Africa), regional DRR platforms should pair Google Open Buildings with Microsoft Global ML Building Footprints or OpenStreetMap extracts.

### 5.3 Methodological Limitations and Safeguards

Several limitations warrant transparent consideration: (1) **Non-causality:** Spatial overlap in PCUFZ maps identifies co-located watershed conditioning and satellite-detected cascade impacts rather than proving structural engineering causation, which requires geotechnical dam inspection. (2) **Arid Soil-Wetting SAR Artifacts:** As observed across Derna's flat southern interior plateau (`~296 km²`), intense rainfall over dry sand/karst produces specular backscatter drops indistinguishable from shallow standing water in C-band GRD intensity alone; coupling detections with downstream dam-corridor susceptibility (`f_dam_corridor`) and HAND thresholds mitigates but does not eliminate plateau false positives outside the canyon. (3) **Population Temporal Lag:** WorldPop 2020 (latest harmonized global GEE release) predates 2023–2024 urban growth and IDP camp expansion in Maiduguri, meaning true 2024 human exposure likely exceeds our conservative 274,091 estimate (consistent with humanitarian displacement reports exceeding 400,000 residents). (4) **Reproducibility and Transferability:** Because the entire six-stage pipeline runs in a single open GEE script (`gee/africa_dam_flood_cascades_pipeline.js`) using exclusively public GEE datasets, it can be rapidly transferred to emerging semi-arid African dam-cascade events—such as the May 2025 Mokwa (Niger State, Nigeria) flash-flood cascade—within hours of post-event satellite acquisition.

---

## 6. Conclusions

We developed and independently validated a reproducible, six-stage Google Earth Engine comparative framework for extreme-rainfall and dam-failure cascading urban flood hazards across semi-arid Africa, contrasting Maiduguri (Nigeria, 2024) and Derna (Libya, 2023). Our findings establish four core conclusions:

1. **Contrasting Preconditioning vs. Cloudburst Triggers:** Maiduguri's Alau Dam cascade followed prolonged Sahelian monsoonal saturation (251.6 mm 30-day rainfall; Alau Reservoir held at 19.8 km² before a 37% post-breach drawdown), whereas Derna's twin-dam collapse followed an extreme sub-daily medicane cloudburst (GPM IMERG 173.8 mm/day, 61.6 mm/hr) over a dry ephemeral impoundment—an event severely missed by CHIRPS Daily (1.4 mm).
2. **Multi-Sensor Fusion Closes the Urban SAR Blind Spot:** Standard Sentinel-1 SAR open-water mapping missed 98.3% of flooded urban area in Maiduguri (urban F1 = 0.033; 0.6% damaged-building hit rate), underestimating exposed residents by 6.6× and exposed buildings by 38.9×. Fusing orbit-separated SAR with Sentinel-2 water, scour/mud, and urban disruption proxies raised overall Maiduguri accuracy to F1 = 0.726 (IoU = 0.570, Precision = 0.940), improved urban F1 18-fold (0.585), and lifted damaged-building hit rates 55-fold (33.0% exact; 46.1% within 30 m).
3. **Rapid-Recession Gains and Physical Limits:** In Derna, where 96.6% of the EMS extent was dry flood trace, the hybrid framework still delivered +42% IoU gain against Copernicus EMS (F1 = 0.348) and +61% IoU gain against UNOSAT Pléiades (F1 = 0.305), while highlighting the physical necessity of VHR optical or InSAR coherence data for steep flash-flood damage grading.
4. **Actionable Sub-Basin Prioritization:** Two contiguous HydroBASINS Level-12 sub-basins downstream of Alau Dam concentrate 87.4% of Maiduguri's exposed population (239,591) and 85.7% of exposed buildings (39,948), providing clear spatial targets for dam-safety retrofits, early warning, and resilient urban land-use planning across semi-arid Africa.

---

## Data and Code Availability

All primary satellite, terrain, hydrological, and exposure datasets are publicly available in the Google Earth Engine Data Catalog. Independent operational validation vectors were obtained from the Copernicus Emergency Management Service (`EMSR753` and `EMSR696`, https://mapping.emergency.copernicus.eu/) and UNITAR-UNOSAT via the Humanitarian Data Exchange (`FL20230912LBY` and `FL20240902NGA`, https://data.humdata.org/). All source code—including the self-contained six-stage GEE JavaScript pipeline (`gee/africa_dam_flood_cascades_pipeline.js`), automated validation download and auditing utilities (`scripts/download_validation_data.py`, `scripts/prepare_validation_data.py`), and zero-dependency statistical figure and cartographic map rendering scripts (`scripts/generate_figures.py`, `scripts/render_spatial_maps.py`)—is openly available on GitHub at https://github.com/abdullyahuza/africa-dam-flood-cascades-gee for full reproducibility.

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
