# Validation Shapefile Audit & GEE Upload Preparation Report

- **Total shapefiles audited:** 107
- **GEE-ready EPSG:4326 packages created:** 12

## GEE Upload Packages (`data/processed/gee_upload/`)

| Asset Name | Geometry | Features | Source CRS | WGS 84 Bounding Box `[W, S, E, N]` | Key Fields |
|---|---|---:|---|---|---|
| `EMSR696_derna_aoi` | Polygon | 1 | EPSG:4326 (WGS 84) | `[22.519743, 32.656073, 22.687942, 32.807573]` | `emsr_id, glide_no, area_id, locality, map_type` |
| `EMSR696_derna_damage` | Point | 3979 | EPSG:4326 (WGS 84) | `[22.533466, 32.664321, 22.68461, 32.799914]` | `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id...` |
| `EMSR696_derna_flood` | Polygon | 26 | EPSG:4326 (WGS 84) | `[22.523024, 32.657485, 22.686749, 32.802443]` | `event_type, obj_desc, det_method, notation, dmg_src_id, area` |
| `EMSR753_maiduguri_aoi` | Polygon | 1 | EPSG:4326 (WGS 84) | `[13.115377, 11.716951, 13.296228, 11.89568]` | `emsr_id, glide_no, area_id, locality, map_type` |
| `EMSR753_maiduguri_dam` | PolyLine | 1 | EPSG:4326 (WGS 84) | `[13.278238, 11.722248, 13.279939, 11.723499]` | `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id...` |
| `EMSR753_maiduguri_damage` | Polygon | 1837 | EPSG:4326 (WGS 84) | `[13.120476, 11.730819, 13.286145, 11.890994]` | `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id...` |
| `EMSR753_maiduguri_flood` | Polygon | 58 | EPSG:4326 (WGS 84) | `[13.122767, 11.717026, 13.296228, 11.895677]` | `event_type, obj_desc, det_method, notation, dmg_src_id, area` |
| `FL20230912LBY_derna_phr_flood` | Polygon | 1 | EPSG:4326 (WGS 84) | `[22.576261, 32.659028, 22.654384, 32.774756]` | `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2...` |
| `FL20230912LBY_derna_phr_structures` | Point | 2217 | EPSG:4326 (WGS 84) | `[22.622788, 32.751865, 22.653667, 32.773737]` | `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag...` |
| `FL20230912LBY_derna_s2_flood` | Polygon | 1 | EPSG:4326 (WGS 84) | `[22.626344, 32.749977, 22.654384, 32.774756]` | `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2...` |
| `FL20230912LBY_derna_s2_infra` | Point | 8 | EPSG:4326 (WGS 84) | `[22.577038, 32.659456, 22.652217, 32.766848]` | `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag...` |
| `FL20240902NGA_nigeria_viirs_prebreach_flood` | Polygon | 1 | EPSG:4326 (WGS 84) | `[2.707716, 4.452384, 14.674944, 13.893984]` | `SHAPE_Leng, SHAPE_Area, Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat...` |

## Detailed Layer Schema & Attribute Value Distributions

### `EMSR696_AOI01_GRA_PRODUCT_areaOfInterestA_v1`
- **Source:** `data/extracted/EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_areaOfInterestA_v1.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.519743, 32.656073, 22.687942, 32.807573]`
- **Fields:** `emsr_id, glide_no, area_id, locality, map_type`
- **Key attribute distributions:**
  - `emsr_id`: `{"EMSR696": 1}`
  - `glide_no`: `{"FL-2023-000170-LBY": 1}`
  - `area_id`: `{"01": 1}`
  - `locality`: `{"Derna": 1}`
  - `map_type`: `{"Grading": 1}`

### `EMSR696_AOI01_GRA_PRODUCT_builtUpP_v1`
- **Source:** `data/extracted/EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_builtUpP_v1.shp`
- **Geometry / Count:** Point (3979 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.533466, 32.664321, 22.68461, 32.799914]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"11-Residential Buildings": 3925, "12-Non-residential Buildings": 54}`
  - `name`: `{"Unknown": 3979}`
  - `info`: `{"997-Not Applicable": 3925, "127-Other non-residential buildings": 35, "1280-Cemetery": 7, "1263-School, university and research buildings": 7, "1272-Buildings used as places of worship and for religious activities": 3, "1211-Hotel buildings": 1, "1264-Hospital or institutional care buildings": 1}`
  - `simplified`: `{"Residential": 3925, "Non residential": 46, "School, university and research buildings": 7, "Hospital or institutional care buildings": 1}`
  - `damage_gra`: `{"Damaged": 3100, "Destroyed": 876, "Possibly damaged": 3}`
  - `det_method`: `{"Photo-interpretation": 3979}`

### `EMSR696_AOI01_GRA_PRODUCT_facilitiesA_v1`
- **Source:** `data/extracted/EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_facilitiesA_v1.shp`
- **Geometry / Count:** Polygon (16 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.566513, 32.746603, 22.666598, 32.788221]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"24-Other Civil Engineering Works": 14, "215-Harbours, waterways, dams and other waterworks": 2}`
  - `name`: `{"Unknown": 16}`
  - `info`: `{"2411-Sports grounds": 11, "2412-Other sport and recreation constructions": 3, "2152-Dams": 2}`
  - `simplified`: `{"Sport and recreation constructions": 14, "Dam": 2}`
  - `damage_gra`: `{"Possibly damaged": 10, "Destroyed": 6}`
  - `det_method`: `{"Photo-interpretation": 16}`

### `EMSR696_AOI01_GRA_PRODUCT_facilitiesL_v1`
- **Source:** `data/extracted/EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_facilitiesL_v1.shp`
- **Geometry / Count:** PolyLine (7 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.521214, 32.658748, 22.668906, 32.793807]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"22-Pipelines, Communication and Electricity Lines": 6, "215-Harbours, waterways, dams and other waterworks": 1}`
  - `name`: `{"Unknown": 7}`
  - `info`: `{"2214-Long-distance electricity lines": 6, "2152-Dams": 1}`
  - `simplified`: `{"Long-distance pipelines or lines": 6, "Dam": 1}`
  - `damage_gra`: `{"Possibly damaged": 6, "Destroyed": 1}`
  - `det_method`: `{"Photo-interpretation": 7}`

### `EMSR696_AOI01_GRA_PRODUCT_imageFootprintA_v1`
- **Source:** `data/extracted/EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_imageFootprintA_v1.shp`
- **Geometry / Count:** Polygon (39 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.514424, 32.650789, 22.693294, 32.81178]`
- **Fields:** `obj_type, or_src_id`
- **Key attribute distributions:**
  - `obj_type`: `{"Not Analysed": 35, "Image Footprint": 4}`
  - `or_src_id`: `{"4": 36, "1": 1, "2": 1, "3": 1}`

### `EMSR696_AOI01_GRA_PRODUCT_observedEventA_v1`
- **Source:** `data/extracted/EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_observedEventA_v1.shp`
- **Geometry / Count:** Polygon (26 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.523024, 32.657485, 22.686749, 32.802443]`
- **Fields:** `event_type, obj_desc, det_method, notation, dmg_src_id, area`
- **Key attribute distributions:**
  - `event_type`: `{"5-Flood": 26}`
  - `obj_desc`: `{"Flash flood": 26}`
  - `det_method`: `{"Photo-interpretation": 26}`
  - `notation`: `{"Flood trace": 19, "Flooded area": 7}`
  - `dmg_src_id`: `{"4": 26}`
  - `area`: `{"1.40698950027e-001": 1, "1.49789457289e-001": 1, "3.15954056607e+000": 1, "5.54677181767e+000": 1, "4.99723591967e+000": 1, "6.58880954386e-001": 1, "6.68506833312e+000": 1, "2.66311813280e-001": 1, "4.21386127215e-001": 1, "3.29627337839e-001": 1, "5.48277704556e-001": 1, "8.98648989902e+000": 1}`

### `EMSR696_AOI01_GRA_PRODUCT_transportationA_v1`
- **Source:** `data/extracted/EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_transportationA_v1.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.650882, 32.759699, 22.658587, 32.766756]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"215-Harbours, waterways, dams and other waterworks": 1}`
  - `name`: `{"Derna Port": 1}`
  - `info`: `{"21510-Harbours": 1}`
  - `simplified`: `{"Harbour": 1}`
  - `damage_gra`: `{"Damaged": 1}`
  - `det_method`: `{"Photo-interpretation": 1}`

### `EMSR696_AOI01_GRA_PRODUCT_transportationL_v1`
- **Source:** `data/extracted/EMSR696_AOI01_GRA_PRODUCT_v1/EMSR696_AOI01_GRA_PRODUCT_transportationL_v1.shp`
- **Geometry / Count:** PolyLine (348 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.520081, 32.656552, 22.684619, 32.804406]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"211-Highways, Streets and Roads": 329, "214-Bridges, Elevated Highways, Tunnels and Subways": 19}`
  - `name`: `{"Unknown": 348}`
  - `info`: `{"21122-Local Road": 253, "2111-Highways": 34, "21120-Primary Road": 29, "2141-Bridges and elevated highways": 19, "21124-Cart Track": 8, "21121-Secondary Road": 5}`
  - `simplified`: `{"Local roads": 253, "Highway": 34, "Main roads": 34, "Bridges and elevated highways": 19, "Tracks": 8}`
  - `damage_gra`: `{"Possibly damaged": 238, "Destroyed": 89, "Damaged": 21}`
  - `det_method`: `{"Photo-interpretation": 348}`

### `EMSR753_AOI01_GRA_MONIT01_areaOfInterestA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_areaOfInterestA_v1.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.115377, 11.716951, 13.296228, 11.89568]`
- **Fields:** `emsr_id, glide_no, area_id, locality, map_type`
- **Key attribute distributions:**
  - `emsr_id`: `{"EMSR753": 1}`
  - `glide_no`: `{"Not Applicable": 1}`
  - `area_id`: `{"01": 1}`
  - `locality`: `{"Maiduguri": 1}`
  - `map_type`: `{"Grading-Monit01": 1}`

### `EMSR753_AOI01_GRA_MONIT01_builtUpA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_builtUpA_v1.shp`
- **Geometry / Count:** Polygon (1837 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.120476, 11.730819, 13.286145, 11.890994]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value, real`
- **Key attribute distributions:**
  - `obj_type`: `{"11-Residential Buildings": 1829, "12-Non-residential Buildings": 8}`
  - `name`: `{"Unknown": 1829, "Monday Market": 3, "University Of Maiduguri Teaching Hospital": 3, "Kullogumna Primary School": 1, "Federal Government College": 1}`
  - `info`: `{"997-Not Applicable": 1829, "123-Wholesale and retail trade buildings": 3, "1264-Hospital or institutional care buildings": 3, "1263-School, university and research buildings": 2}`
  - `simplified`: `{"Residential": 1829, "Non residential": 3, "Hospital or institutional care buildings": 3, "School, university and research buildings": 2}`
  - `damage_gra`: `{"Possibly damaged": 1834, "Damaged": 3}`
  - `det_method`: `{"Photo-interpretation": 1837}`

### `EMSR753_AOI01_GRA_MONIT01_facilitiesA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_facilitiesA_v1.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.180764, 11.86235, 13.18144, 11.863106]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"24-Other Civil Engineering Works": 1}`
  - `name`: `{"Unknown": 1}`
  - `info`: `{"2412-Other sport and recreation constructions": 1}`
  - `simplified`: `{"Sport and recreation constructions": 1}`
  - `damage_gra`: `{"Possibly damaged": 1}`
  - `det_method`: `{"Photo-interpretation": 1}`

### `EMSR753_AOI01_GRA_MONIT01_facilitiesL_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_facilitiesL_v1.shp`
- **Geometry / Count:** PolyLine (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.278238, 11.722248, 13.279939, 11.723499]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"215-Harbours, waterways, dams and other waterworks": 1}`
  - `name`: `{"Unknown": 1}`
  - `info`: `{"2152-Dams": 1}`
  - `simplified`: `{"Dam": 1}`
  - `damage_gra`: `{"Destroyed": 1}`
  - `det_method`: `{"Photo-interpretation": 1}`

### `EMSR753_AOI01_GRA_MONIT01_imageFootprintA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_imageFootprintA_v1.shp`
- **Geometry / Count:** Polygon (30 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.110796, 11.707787, 13.296931, 11.895681]`
- **Fields:** `obj_type, or_src_id`
- **Key attribute distributions:**
  - `obj_type`: `{"Not Analysed": 27, "Image Footprint": 3}`
  - `or_src_id`: `{"3": 20, "997": 8, "1": 1, "4": 1}`

### `EMSR753_AOI01_GRA_MONIT01_observedEventA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_observedEventA_v1.shp`
- **Geometry / Count:** Polygon (58 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.122767, 11.717026, 13.296228, 11.895677]`
- **Fields:** `event_type, obj_desc, det_method, notation, dmg_src_id, area`
- **Key attribute distributions:**
  - `event_type`: `{"5-Flood": 58}`
  - `obj_desc`: `{"Riverine flood": 58}`
  - `det_method`: `{"Photo-interpretation": 58}`
  - `notation`: `{"Flooded area": 58}`
  - `dmg_src_id`: `{"3": 58}`
  - `area`: `{"7086.619272": 1, "1.195986": 1, "1.451957": 1, "0.015249": 1, "0.012420": 1, "0.019062": 1, "0.219830": 1, "0.124413": 1, "0.029995": 1, "0.027170": 1, "0.004849": 1, "0.022206": 1}`

### `EMSR753_AOI01_GRA_MONIT01_transportationL_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_MONIT01_v1/EMSR753_AOI01_GRA_MONIT01_transportationL_v1.shp`
- **Geometry / Count:** PolyLine (2763 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.123591, 11.718291, 13.296204, 11.89566]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"211-Highways, Streets and Roads": 2743, "212-Railways": 20}`
  - `name`: `{"Unknown": 2730, "Kashim Ibrahim Road": 8, "Muna Kumburi GDSS": 5, "B-8": 3, "Shehu Laminu Way": 2, "B-8800": 2, "B-8801": 2, "B-8802": 2, "B-86": 2, "Damboa Road": 2, "B-8700": 1, "B-81": 1}`
  - `info`: `{"21122-Local Road": 2018, "21124-Cart Track": 560, "21121-Secondary Road": 65, "21123-No Driveway": 38, "21120-Primary Road": 32, "2111-Highways": 30, "2121-Long-distance railways": 20}`
  - `simplified`: `{"Local roads": 2018, "Tracks": 598, "Main roads": 97, "Highway": 30, "Railways": 20}`
  - `damage_gra`: `{"Possibly damaged": 2760, "Destroyed": 3}`
  - `det_method`: `{"Photo-interpretation": 2734, "Not Applicable": 29}`

### `EMSR753_AOI01_GRA_PRODUCT_areaOfInterestA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_PRODUCT_v1/EMSR753_AOI01_GRA_PRODUCT_areaOfInterestA_v1.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.132013, 11.717329, 13.288308, 11.861111]`
- **Fields:** `emsr_id, glide_no, area_id, locality, map_type`
- **Key attribute distributions:**
  - `emsr_id`: `{"EMSR753": 1}`
  - `glide_no`: `{"Not Applicable": 1}`
  - `area_id`: `{"01": 1}`
  - `locality`: `{"Maiduguri": 1}`
  - `map_type`: `{"Grading": 1}`

### `EMSR753_AOI01_GRA_PRODUCT_builtUpA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_PRODUCT_v1/EMSR753_AOI01_GRA_PRODUCT_builtUpA_v1.shp`
- **Geometry / Count:** Polygon (580 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.145931, 11.730819, 13.269184, 11.859848]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value, real`
- **Key attribute distributions:**
  - `obj_type`: `{"11-Residential Buildings": 573, "12-Non-residential Buildings": 7}`
  - `name`: `{"Unknown": 573, "Monday Market": 3, "University Of Maiduguri Teaching Hospital": 3, "Kullogumna Primary School": 1}`
  - `info`: `{"997-Not Applicable": 573, "123-Wholesale and retail trade buildings": 3, "1264-Hospital or institutional care buildings": 3, "1263-School, university and research buildings": 1}`
  - `simplified`: `{"Residential": 573, "Non residential": 3, "Hospital or institutional care buildings": 3, "School, university and research buildings": 1}`
  - `damage_gra`: `{"Possibly damaged": 577, "Damaged": 3}`
  - `det_method`: `{"Photo-interpretation": 580}`

### `EMSR753_AOI01_GRA_PRODUCT_facilitiesL_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_PRODUCT_v1/EMSR753_AOI01_GRA_PRODUCT_facilitiesL_v1.shp`
- **Geometry / Count:** PolyLine (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.278238, 11.722248, 13.279939, 11.723499]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"215-Harbours, waterways, dams and other waterworks": 1}`
  - `name`: `{"Unknown": 1}`
  - `info`: `{"2152-Dams": 1}`
  - `simplified`: `{"Dam": 1}`
  - `damage_gra`: `{"Destroyed": 1}`
  - `det_method`: `{"Photo-interpretation": 1}`

### `EMSR753_AOI01_GRA_PRODUCT_imageFootprintA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_PRODUCT_v1/EMSR753_AOI01_GRA_PRODUCT_imageFootprintA_v1.shp`
- **Geometry / Count:** Polygon (54 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.127426, 11.716881, 13.28875, 11.86569]`
- **Fields:** `obj_type, or_src_id`
- **Key attribute distributions:**
  - `obj_type`: `{"Not Analysed": 50, "Image Footprint": 2, "Not Analysed - No data": 2}`
  - `or_src_id`: `{"2": 52, "1": 2}`

### `EMSR753_AOI01_GRA_PRODUCT_observedEventA_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_PRODUCT_v1/EMSR753_AOI01_GRA_PRODUCT_observedEventA_v1.shp`
- **Geometry / Count:** Polygon (27 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.146131, 11.717471, 13.286545, 11.859609]`
- **Fields:** `event_type, obj_desc, det_method, notation, dmg_src_id, area`
- **Key attribute distributions:**
  - `event_type`: `{"5-Flood": 27}`
  - `obj_desc`: `{"Riverine flood": 27}`
  - `det_method`: `{"Photo-interpretation": 27}`
  - `notation`: `{"Flooded area": 27}`
  - `dmg_src_id`: `{"2": 27}`
  - `area`: `{"2.397388": 1, "0.015249": 1, "0.012420": 1, "0.019062": 1, "0.219830": 1, "0.124413": 1, "0.029995": 1, "0.027170": 1, "0.004849": 1, "0.022206": 1, "0.010668": 1, "0.005549": 1}`

### `EMSR753_AOI01_GRA_PRODUCT_transportationL_v1`
- **Source:** `data/extracted/EMSR753_AOI01_GRA_PRODUCT_v1/EMSR753_AOI01_GRA_PRODUCT_transportationL_v1.shp`
- **Geometry / Count:** PolyLine (742 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[13.146981, 11.718579, 13.28422, 11.859445]`
- **Fields:** `obj_type, name, info, simplified, damage_gra, det_method, notation, or_src_id, dmg_src_id, cd_value`
- **Key attribute distributions:**
  - `obj_type`: `{"211-Highways, Streets and Roads": 742}`
  - `name`: `{"Unknown": 733, "Kashim Ibrahim Road": 6, "Muna Kumburi GDSS": 1, "Damboa Road": 1, "Gidan YanManguno": 1}`
  - `info`: `{"21122-Local Road": 595, "21124-Cart Track": 63, "21121-Secondary Road": 44, "2111-Highways": 14, "21120-Primary Road": 14, "21123-No Driveway": 12}`
  - `simplified`: `{"Local roads": 595, "Tracks": 75, "Main roads": 58, "Highway": 14}`
  - `damage_gra`: `{"Possibly damaged": 739, "Destroyed": 3}`
  - `det_method`: `{"Photo-interpretation": 742}`

### `PHR_20230913_AffectedStructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PHR_20230913_AffectedStructure_Derna.shp`
- **Geometry / Count:** Point (2217 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.622788, 32.751865, 22.653667, 32.773737]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 2217}`
  - `SensorID`: `{"35": 2217}`
  - `Main_Damag`: `{"13": 2217}`
  - `d_SensorID`: `{"Pleiades": 2217}`

### `PHR_20230913_AnalysisExtent_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PHR_20230913_AnalysisExtent_Al_Tamimi.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.01973, 32.304061, 23.141618, 32.472386]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 1}`
  - `SensorID`: `{"35": 1}`
  - `Area_m2`: `{"1.46713223317e+08": 1}`
  - `GlobalID`: `{"{4BF776C3-4CC6-4B41-BA9C-73FEA285398A}": 1}`
  - `StaffID`: `{"219": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PHR_20230913_DamagedStructure_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PHR_20230913_DamagedStructure_Al_Tamimi.shp`
- **Geometry / Count:** Point (128 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.050874, 32.323127, 23.100592, 32.447172]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 128}`
  - `SensorID`: `{"35": 128}`
  - `Main_Damag`: `{"13": 112, "4": 16}`
  - `d_SensorID`: `{"Pleiades": 128}`

### `PHR_20230913_FloodExtent_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PHR_20230913_FloodExtent_Al_Tamimi.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.022546, 32.311578, 23.141617, 32.449047]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"35": 1}`
  - `Sensor_Dat`: `{"20230913": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"1.90559759831e+07": 1}`
  - `Area_ha`: `{"1.90559759831e+03": 1}`

### `PHR_20230913_FloodExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PHR_20230913_FloodExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.576261, 32.659028, 22.654384, 32.774756]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"44": 1}`
  - `Sensor_Dat`: `{"20230912": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"4.96311036745e+06": 1}`
  - `Area_ha`: `{"4.96311036745e+02": 1}`

### `PT_20230914_AnalysisExtent_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PT_20230914_AnalysisExtent_Bujarrar.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.514612, 32.474375, 20.563473, 32.502937]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, Shape_Leng, Shape_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230914": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"1.18395318848e+07": 1}`
  - `GlobalID`: `{"{98327A0F-D7A3-4358-B699-EC1030A48024}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230914_CloudObstruction_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PT_20230914_CloudObstruction_Bujarrar.shp`
- **Geometry / Count:** Polygon (12 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.516719, 32.47609, 20.553863, 32.499249]`
- **Fields:** `Confidence, SensorDate, SensorID, FieldValid, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, Staff_ID, Shape_Leng, Shape_Area, d_Confiden, d_SensorID, d_FieldVal, d_StaffID`
- **Key attribute distributions:**
  - `SensorID`: `{"0": 12}`
  - `Area_m2`: `{"1.14908072014e+05": 1, "2.35271119341e+05": 1, "1.81423300080e+05": 1, "3.83726564997e+04": 1, "8.22600752060e+04": 1, "1.80293897273e+05": 1, "5.41940066439e+03": 1, "2.64346557464e+04": 1, "7.98668441847e+03": 1, "4.43850051110e+03": 1, "1.94589300987e+03": 1, "2.39093169807e+04": 1}`
  - `Area_ha`: `{"1.14908e+01": 1, "2.35271e+01": 1, "1.81423e+01": 1, "3.83727e+00": 1, "8.22601e+00": 1, "1.80294e+01": 1, "5.41940e-01": 1, "2.64347e+00": 1, "7.98668e-01": 1, "4.43850e-01": 1, "1.94589e-01": 1, "2.39093e+00": 1}`
  - `Shape_Area`: `{"1.10256130090e-05": 1, "2.25740991531e-05": 1, "1.74062664029e-05": 1, "3.68180889769e-06": 1, "7.89289169859e-06": 1, "1.72981770480e-05": 1, "5.19966629281e-07": 1, "2.53614739921e-06": 1, "7.66253346737e-07": 1, "4.25835928905e-07": 1, "1.86674968525e-07": 1, "2.29363009141e-06": 1}`

### `PT_20230914_FloodWater_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PT_20230914_FloodWater_Bujarrar.shp`
- **Geometry / Count:** Polygon (34 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.508459, 32.491183, 20.577557, 32.522178]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, Shape_Leng, Shape_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 34}`
  - `Sensor_ID`: `{"49": 34}`
  - `Sensor_Dat`: `{"20230914": 34}`
  - `Water_Stat`: `{"1": 34}`
  - `Area_m2`: `{"2.34952146583e+04": 1, "2.53861516391e+03": 1, "2.58992960465e+03": 1, "3.12094127311e+03": 1, "3.74663233414e+03": 1, "1.09751837837e+04": 1, "7.88912157106e+02": 1, "2.34815393802e+05": 1, "5.11527706347e+02": 1, "2.55798878855e+03": 1, "3.46380290354e+03": 1, "6.12937428364e+02": 1}`
  - `Area_ha`: `{"2.34952146583e+00": 1, "2.53861516391e-01": 1, "2.58992960465e-01": 1, "3.12094127311e-01": 1, "3.74663233414e-01": 1, "1.09751837837e+00": 1, "7.88912157106e-02": 1, "2.34815393802e+01": 1, "5.11527706347e-02": 1, "2.55798878855e-01": 1, "3.46380290354e-01": 1, "6.12937428364e-02": 1}`

### `PT_20230917_AnalysisExtent_AlMabni`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PT_20230917_AnalysisExtent_AlMabni.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.430666, 32.420108, 20.524105, 32.511564]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"4.30740752394e+07": 1}`
  - `GlobalID`: `{"{CE750E0C-0B03-4166-82CC-E6C624E49826}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230917_AnalysisExtent_Tocra`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PT_20230917_AnalysisExtent_Tocra.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.513223, 32.485357, 20.624848, 32.553034]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"4.41476133778e+07": 1}`
  - `GlobalID`: `{"{7830BEE1-70D5-4609-ACD0-F6586B103A58}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230917_DamageSites_Tocra`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PT_20230917_DamageSites_Tocra.shp`
- **Geometry / Count:** Point (4 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.557678, 32.530312, 20.559332, 32.530598]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 4}`
  - `SensorID`: `{"49": 4}`
  - `Main_Damag`: `{"4": 4}`
  - `d_SensorID`: `{"PlanetLabs": 4}`

### `PT_20230917_FloodWater_AlMabni`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PT_20230917_FloodWater_AlMabni.shp`
- **Geometry / Count:** Polygon (77 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.437838, 32.430309, 20.519922, 32.508214]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 77}`
  - `Sensor_ID`: `{"49": 77}`
  - `Sensor_Dat`: `{"20230917": 77}`
  - `Water_Stat`: `{"1": 77}`
  - `Area_m2`: `{"1.26610461602e+03": 1, "4.25471907266e+03": 1, "4.97020547290e+03": 1, "9.57204437797e+02": 1, "1.28463866694e+03": 1, "2.54069632159e+02": 1, "1.79161512202e+02": 1, "8.29563350868e+02": 1, "6.70312503837e+02": 1, "2.81789620411e+04": 1, "1.00990362143e+03": 1, "3.70891329088e+02": 1}`
  - `Area_ha`: `{"1.26610461602e-01": 1, "4.25471907266e-01": 1, "4.97020547290e-01": 1, "9.57204437797e-02": 1, "1.28463866694e-01": 1, "2.54069632159e-02": 1, "1.79161512202e-02": 1, "8.29563350868e-02": 1, "6.70312503837e-02": 1, "2.81789620411e+00": 1, "1.00990362143e-01": 1, "3.70891329088e-02": 1}`

### `PT_20230917_FloodWater_Tocra`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/PT_20230917_FloodWater_Tocra.shp`
- **Geometry / Count:** Polygon (11 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.529728, 32.510623, 20.591589, 32.545865]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 11}`
  - `Sensor_ID`: `{"49": 11}`
  - `Sensor_Dat`: `{"20230917": 11}`
  - `Water_Stat`: `{"1": 11}`
  - `Area_m2`: `{"4.50520204306e+04": 1, "1.18217358049e+03": 1, "6.31672681073e+03": 1, "4.66373403777e+02": 1, "8.27776351646e+02": 1, "2.12641921082e+03": 1, "5.84858859120e+02": 1, "6.20421323368e+02": 1, "1.32646326861e+04": 1, "4.06860970102e+03": 1, "5.67501170562e+02": 1}`
  - `Area_ha`: `{"4.50520204306e+00": 1, "1.18217358049e-01": 1, "6.31672681073e-01": 1, "4.66373403777e-02": 1, "8.27776351646e-02": 1, "2.12641921082e-01": 1, "5.84858859120e-02": 1, "6.20421323368e-02": 1, "1.32646326861e+00": 1, "4.06860970102e-01": 1, "5.67501170562e-02": 1}`

### `S2_20230912_AffectedInfrastructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/S2_20230912_AffectedInfrastructure_Derna.shp`
- **Geometry / Count:** Point (8 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.577038, 32.659456, 22.652217, 32.766848]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu`
- **Key attribute distributions:**
  - `SiteID`: `{"22": 5, "48": 2, "49": 1}`
  - `SensorDate`: `{"20230912": 8}`
  - `SensorID`: `{"44": 8}`
  - `Confidence`: `{"4": 8}`
  - `FieldValid`: `{"0": 8}`
  - `Main_Damag`: `{"13": 8}`

### `S2_20230912_AffectedStructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/S2_20230912_AffectedStructure_Derna.shp`
- **Geometry / Count:** Point (2180 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.626468, 32.751865, 22.653667, 32.773737]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 2180}`
  - `SensorID`: `{"44": 2180}`
  - `Main_Damag`: `{"13": 2180}`
  - `d_SensorID`: `{"Sentinel-2": 2180}`

### `S2_20230912_AnalysisExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/S2_20230912_AnalysisExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.622385, 32.744461, 22.6598, 32.778413]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, Area_ha`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 1}`
  - `SensorID`: `{"44": 1}`
  - `Area_m2`: `{"1.19081663310e+07": 1}`
  - `GlobalID`: `{"{69C98F8F-D656-46B8-A759-1D3FC4F46058}": 1}`
  - `StaffID`: `{"18": 1}`
  - `EventCode`: `{"Fl20230912LBY": 1}`

### `S2_20230912_CloudObstruction_Derna`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/S2_20230912_CloudObstruction_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.56467, 32.690966, 22.725467, 32.803811]`
- **Fields:** `Confidence, SensorDate, SensorID, FieldValid, Notes, Area_m2, GlobalID, StaffID, EventCode, Shape_Leng, Shape_Area, Area_ha, Staff_ID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 1}`
  - `SensorID`: `{"44": 1}`
  - `Area_m2`: `{"2.78274375021e+07": 1}`
  - `Shape_Area`: `{"2.67748869872e-03": 1}`
  - `Area_ha`: `{"2.78274e+03": 1}`

### `S2_20230912_FloodExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_derna_city/FL20230912LBY_SHP/S2_20230912_FloodExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.626344, 32.749977, 22.654384, 32.774756]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"44": 1}`
  - `Sensor_Dat`: `{"20230912": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"3.15219392215e+06": 1}`
  - `Area_ha`: `{"3.15219392215e+02": 1}`

### `PHR_20230913_AffectedStructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PHR_20230913_AffectedStructure_Derna.shp`
- **Geometry / Count:** Point (2217 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.622788, 32.751865, 22.653667, 32.773737]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 2217}`
  - `SensorID`: `{"35": 2217}`
  - `Main_Damag`: `{"13": 2217}`
  - `d_SensorID`: `{"Pleiades": 2217}`

### `PHR_20230913_AnalysisExtent_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PHR_20230913_AnalysisExtent_Al_Tamimi.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.01973, 32.304061, 23.141618, 32.472386]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 1}`
  - `SensorID`: `{"35": 1}`
  - `Area_m2`: `{"1.46713223317e+08": 1}`
  - `GlobalID`: `{"{4BF776C3-4CC6-4B41-BA9C-73FEA285398A}": 1}`
  - `StaffID`: `{"219": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PHR_20230913_DamagedStructure_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PHR_20230913_DamagedStructure_Al_Tamimi.shp`
- **Geometry / Count:** Point (128 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.050874, 32.323127, 23.100592, 32.447172]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 128}`
  - `SensorID`: `{"35": 128}`
  - `Main_Damag`: `{"13": 112, "4": 16}`
  - `d_SensorID`: `{"Pleiades": 128}`

### `PHR_20230913_FloodExtent_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PHR_20230913_FloodExtent_Al_Tamimi.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.022546, 32.311578, 23.141617, 32.449047]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"35": 1}`
  - `Sensor_Dat`: `{"20230913": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"1.90559759831e+07": 1}`
  - `Area_ha`: `{"1.90559759831e+03": 1}`

### `PHR_20230913_FloodExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PHR_20230913_FloodExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.576261, 32.659028, 22.654384, 32.774756]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"44": 1}`
  - `Sensor_Dat`: `{"20230912": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"4.96311036745e+06": 1}`
  - `Area_ha`: `{"4.96311036745e+02": 1}`

### `PT_20230914_AnalysisExtent_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PT_20230914_AnalysisExtent_Bujarrar.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.514612, 32.474375, 20.563473, 32.502937]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, Shape_Leng, Shape_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230914": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"1.18395318848e+07": 1}`
  - `GlobalID`: `{"{98327A0F-D7A3-4358-B699-EC1030A48024}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230914_CloudObstruction_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PT_20230914_CloudObstruction_Bujarrar.shp`
- **Geometry / Count:** Polygon (12 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.516719, 32.47609, 20.553863, 32.499249]`
- **Fields:** `Confidence, SensorDate, SensorID, FieldValid, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, Staff_ID, Shape_Leng, Shape_Area, d_Confiden, d_SensorID, d_FieldVal, d_StaffID`
- **Key attribute distributions:**
  - `SensorID`: `{"0": 12}`
  - `Area_m2`: `{"1.14908072014e+05": 1, "2.35271119341e+05": 1, "1.81423300080e+05": 1, "3.83726564997e+04": 1, "8.22600752060e+04": 1, "1.80293897273e+05": 1, "5.41940066439e+03": 1, "2.64346557464e+04": 1, "7.98668441847e+03": 1, "4.43850051110e+03": 1, "1.94589300987e+03": 1, "2.39093169807e+04": 1}`
  - `Area_ha`: `{"1.14908e+01": 1, "2.35271e+01": 1, "1.81423e+01": 1, "3.83727e+00": 1, "8.22601e+00": 1, "1.80294e+01": 1, "5.41940e-01": 1, "2.64347e+00": 1, "7.98668e-01": 1, "4.43850e-01": 1, "1.94589e-01": 1, "2.39093e+00": 1}`
  - `Shape_Area`: `{"1.10256130090e-05": 1, "2.25740991531e-05": 1, "1.74062664029e-05": 1, "3.68180889769e-06": 1, "7.89289169859e-06": 1, "1.72981770480e-05": 1, "5.19966629281e-07": 1, "2.53614739921e-06": 1, "7.66253346737e-07": 1, "4.25835928905e-07": 1, "1.86674968525e-07": 1, "2.29363009141e-06": 1}`

### `PT_20230914_FloodWater_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PT_20230914_FloodWater_Bujarrar.shp`
- **Geometry / Count:** Polygon (34 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.508459, 32.491183, 20.577557, 32.522178]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, Shape_Leng, Shape_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 34}`
  - `Sensor_ID`: `{"49": 34}`
  - `Sensor_Dat`: `{"20230914": 34}`
  - `Water_Stat`: `{"1": 34}`
  - `Area_m2`: `{"2.34952146583e+04": 1, "2.53861516391e+03": 1, "2.58992960465e+03": 1, "3.12094127311e+03": 1, "3.74663233414e+03": 1, "1.09751837837e+04": 1, "7.88912157106e+02": 1, "2.34815393802e+05": 1, "5.11527706347e+02": 1, "2.55798878855e+03": 1, "3.46380290354e+03": 1, "6.12937428364e+02": 1}`
  - `Area_ha`: `{"2.34952146583e+00": 1, "2.53861516391e-01": 1, "2.58992960465e-01": 1, "3.12094127311e-01": 1, "3.74663233414e-01": 1, "1.09751837837e+00": 1, "7.88912157106e-02": 1, "2.34815393802e+01": 1, "5.11527706347e-02": 1, "2.55798878855e-01": 1, "3.46380290354e-01": 1, "6.12937428364e-02": 1}`

### `PT_20230917_AnalysisExtent_AlMabni`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PT_20230917_AnalysisExtent_AlMabni.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.430666, 32.420108, 20.524105, 32.511564]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"4.30740752394e+07": 1}`
  - `GlobalID`: `{"{CE750E0C-0B03-4166-82CC-E6C624E49826}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230917_AnalysisExtent_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PT_20230917_AnalysisExtent_Tocra.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.513223, 32.485357, 20.624848, 32.553034]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"4.41476133778e+07": 1}`
  - `GlobalID`: `{"{7830BEE1-70D5-4609-ACD0-F6586B103A58}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230917_DamageSites_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PT_20230917_DamageSites_Tocra.shp`
- **Geometry / Count:** Point (4 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.557678, 32.530312, 20.559332, 32.530598]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 4}`
  - `SensorID`: `{"49": 4}`
  - `Main_Damag`: `{"4": 4}`
  - `d_SensorID`: `{"PlanetLabs": 4}`

### `PT_20230917_FloodWater_AlMabni`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PT_20230917_FloodWater_AlMabni.shp`
- **Geometry / Count:** Polygon (77 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.437838, 32.430309, 20.519922, 32.508214]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 77}`
  - `Sensor_ID`: `{"49": 77}`
  - `Sensor_Dat`: `{"20230917": 77}`
  - `Water_Stat`: `{"1": 77}`
  - `Area_m2`: `{"1.26610461602e+03": 1, "4.25471907266e+03": 1, "4.97020547290e+03": 1, "9.57204437797e+02": 1, "1.28463866694e+03": 1, "2.54069632159e+02": 1, "1.79161512202e+02": 1, "8.29563350868e+02": 1, "6.70312503837e+02": 1, "2.81789620411e+04": 1, "1.00990362143e+03": 1, "3.70891329088e+02": 1}`
  - `Area_ha`: `{"1.26610461602e-01": 1, "4.25471907266e-01": 1, "4.97020547290e-01": 1, "9.57204437797e-02": 1, "1.28463866694e-01": 1, "2.54069632159e-02": 1, "1.79161512202e-02": 1, "8.29563350868e-02": 1, "6.70312503837e-02": 1, "2.81789620411e+00": 1, "1.00990362143e-01": 1, "3.70891329088e-02": 1}`

### `PT_20230917_FloodWater_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/PT_20230917_FloodWater_Tocra.shp`
- **Geometry / Count:** Polygon (11 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.529728, 32.510623, 20.591589, 32.545865]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 11}`
  - `Sensor_ID`: `{"49": 11}`
  - `Sensor_Dat`: `{"20230917": 11}`
  - `Water_Stat`: `{"1": 11}`
  - `Area_m2`: `{"4.50520204306e+04": 1, "1.18217358049e+03": 1, "6.31672681073e+03": 1, "4.66373403777e+02": 1, "8.27776351646e+02": 1, "2.12641921082e+03": 1, "5.84858859120e+02": 1, "6.20421323368e+02": 1, "1.32646326861e+04": 1, "4.06860970102e+03": 1, "5.67501170562e+02": 1}`
  - `Area_ha`: `{"4.50520204306e+00": 1, "1.18217358049e-01": 1, "6.31672681073e-01": 1, "4.66373403777e-02": 1, "8.27776351646e-02": 1, "2.12641921082e-01": 1, "5.84858859120e-02": 1, "6.20421323368e-02": 1, "1.32646326861e+00": 1, "4.06860970102e-01": 1, "5.67501170562e-02": 1}`

### `S2_20230912_AffectedInfrastructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/S2_20230912_AffectedInfrastructure_Derna.shp`
- **Geometry / Count:** Point (8 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.577038, 32.659456, 22.652217, 32.766848]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu`
- **Key attribute distributions:**
  - `SiteID`: `{"22": 5, "48": 2, "49": 1}`
  - `SensorDate`: `{"20230912": 8}`
  - `SensorID`: `{"44": 8}`
  - `Confidence`: `{"4": 8}`
  - `FieldValid`: `{"0": 8}`
  - `Main_Damag`: `{"13": 8}`

### `S2_20230912_AffectedStructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/S2_20230912_AffectedStructure_Derna.shp`
- **Geometry / Count:** Point (2180 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.626468, 32.751865, 22.653667, 32.773737]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 2180}`
  - `SensorID`: `{"44": 2180}`
  - `Main_Damag`: `{"13": 2180}`
  - `d_SensorID`: `{"Sentinel-2": 2180}`

### `S2_20230912_AnalysisExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/S2_20230912_AnalysisExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.622385, 32.744461, 22.6598, 32.778413]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, Area_ha`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 1}`
  - `SensorID`: `{"44": 1}`
  - `Area_m2`: `{"1.19081663310e+07": 1}`
  - `GlobalID`: `{"{69C98F8F-D656-46B8-A759-1D3FC4F46058}": 1}`
  - `StaffID`: `{"18": 1}`
  - `EventCode`: `{"Fl20230912LBY": 1}`

### `S2_20230912_CloudObstruction_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/S2_20230912_CloudObstruction_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.56467, 32.690966, 22.725467, 32.803811]`
- **Fields:** `Confidence, SensorDate, SensorID, FieldValid, Notes, Area_m2, GlobalID, StaffID, EventCode, Shape_Leng, Shape_Area, Area_ha, Staff_ID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 1}`
  - `SensorID`: `{"44": 1}`
  - `Area_m2`: `{"2.78274375021e+07": 1}`
  - `Shape_Area`: `{"2.67748869872e-03": 1}`
  - `Area_ha`: `{"2.78274e+03": 1}`

### `S2_20230912_FloodExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-centre-east-province-libya/FL20230912LBY_SHP/S2_20230912_FloodExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.626344, 32.749977, 22.654384, 32.774756]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"44": 1}`
  - `Sensor_Dat`: `{"20230912": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"3.15219392215e+06": 1}`
  - `Area_ha`: `{"3.15219392215e+02": 1}`

### `PHR_20230913_AffectedStructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PHR_20230913_AffectedStructure_Derna.shp`
- **Geometry / Count:** Point (2217 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.622788, 32.751865, 22.653667, 32.773737]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 2217}`
  - `SensorID`: `{"35": 2217}`
  - `Main_Damag`: `{"13": 2217}`
  - `d_SensorID`: `{"Pleiades": 2217}`

### `PHR_20230913_AnalysisExtent_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PHR_20230913_AnalysisExtent_Al_Tamimi.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.01973, 32.304061, 23.141618, 32.472386]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 1}`
  - `SensorID`: `{"35": 1}`
  - `Area_m2`: `{"1.46713223317e+08": 1}`
  - `GlobalID`: `{"{4BF776C3-4CC6-4B41-BA9C-73FEA285398A}": 1}`
  - `StaffID`: `{"219": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PHR_20230913_DamagedStructure_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PHR_20230913_DamagedStructure_Al_Tamimi.shp`
- **Geometry / Count:** Point (128 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.050874, 32.323127, 23.100592, 32.447172]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 128}`
  - `SensorID`: `{"35": 128}`
  - `Main_Damag`: `{"13": 112, "4": 16}`
  - `d_SensorID`: `{"Pleiades": 128}`

### `PHR_20230913_FloodExtent_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PHR_20230913_FloodExtent_Al_Tamimi.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.022546, 32.311578, 23.141617, 32.449047]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"35": 1}`
  - `Sensor_Dat`: `{"20230913": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"1.90559759831e+07": 1}`
  - `Area_ha`: `{"1.90559759831e+03": 1}`

### `PHR_20230913_FloodExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PHR_20230913_FloodExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.576261, 32.659028, 22.654384, 32.774756]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"44": 1}`
  - `Sensor_Dat`: `{"20230912": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"4.96311036745e+06": 1}`
  - `Area_ha`: `{"4.96311036745e+02": 1}`

### `PT_20230914_AnalysisExtent_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PT_20230914_AnalysisExtent_Bujarrar.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.514612, 32.474375, 20.563473, 32.502937]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, Shape_Leng, Shape_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230914": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"1.18395318848e+07": 1}`
  - `GlobalID`: `{"{98327A0F-D7A3-4358-B699-EC1030A48024}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230914_CloudObstruction_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PT_20230914_CloudObstruction_Bujarrar.shp`
- **Geometry / Count:** Polygon (12 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.516719, 32.47609, 20.553863, 32.499249]`
- **Fields:** `Confidence, SensorDate, SensorID, FieldValid, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, Staff_ID, Shape_Leng, Shape_Area, d_Confiden, d_SensorID, d_FieldVal, d_StaffID`
- **Key attribute distributions:**
  - `SensorID`: `{"0": 12}`
  - `Area_m2`: `{"1.14908072014e+05": 1, "2.35271119341e+05": 1, "1.81423300080e+05": 1, "3.83726564997e+04": 1, "8.22600752060e+04": 1, "1.80293897273e+05": 1, "5.41940066439e+03": 1, "2.64346557464e+04": 1, "7.98668441847e+03": 1, "4.43850051110e+03": 1, "1.94589300987e+03": 1, "2.39093169807e+04": 1}`
  - `Area_ha`: `{"1.14908e+01": 1, "2.35271e+01": 1, "1.81423e+01": 1, "3.83727e+00": 1, "8.22601e+00": 1, "1.80294e+01": 1, "5.41940e-01": 1, "2.64347e+00": 1, "7.98668e-01": 1, "4.43850e-01": 1, "1.94589e-01": 1, "2.39093e+00": 1}`
  - `Shape_Area`: `{"1.10256130090e-05": 1, "2.25740991531e-05": 1, "1.74062664029e-05": 1, "3.68180889769e-06": 1, "7.89289169859e-06": 1, "1.72981770480e-05": 1, "5.19966629281e-07": 1, "2.53614739921e-06": 1, "7.66253346737e-07": 1, "4.25835928905e-07": 1, "1.86674968525e-07": 1, "2.29363009141e-06": 1}`

### `PT_20230914_FloodWater_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PT_20230914_FloodWater_Bujarrar.shp`
- **Geometry / Count:** Polygon (34 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.508459, 32.491183, 20.577557, 32.522178]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, Shape_Leng, Shape_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 34}`
  - `Sensor_ID`: `{"49": 34}`
  - `Sensor_Dat`: `{"20230914": 34}`
  - `Water_Stat`: `{"1": 34}`
  - `Area_m2`: `{"2.34952146583e+04": 1, "2.53861516391e+03": 1, "2.58992960465e+03": 1, "3.12094127311e+03": 1, "3.74663233414e+03": 1, "1.09751837837e+04": 1, "7.88912157106e+02": 1, "2.34815393802e+05": 1, "5.11527706347e+02": 1, "2.55798878855e+03": 1, "3.46380290354e+03": 1, "6.12937428364e+02": 1}`
  - `Area_ha`: `{"2.34952146583e+00": 1, "2.53861516391e-01": 1, "2.58992960465e-01": 1, "3.12094127311e-01": 1, "3.74663233414e-01": 1, "1.09751837837e+00": 1, "7.88912157106e-02": 1, "2.34815393802e+01": 1, "5.11527706347e-02": 1, "2.55798878855e-01": 1, "3.46380290354e-01": 1, "6.12937428364e-02": 1}`

### `PT_20230917_AnalysisExtent_AlMabni`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PT_20230917_AnalysisExtent_AlMabni.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.430666, 32.420108, 20.524105, 32.511564]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"4.30740752394e+07": 1}`
  - `GlobalID`: `{"{CE750E0C-0B03-4166-82CC-E6C624E49826}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230917_AnalysisExtent_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PT_20230917_AnalysisExtent_Tocra.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.513223, 32.485357, 20.624848, 32.553034]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"4.41476133778e+07": 1}`
  - `GlobalID`: `{"{7830BEE1-70D5-4609-ACD0-F6586B103A58}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230917_DamageSites_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PT_20230917_DamageSites_Tocra.shp`
- **Geometry / Count:** Point (4 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.557678, 32.530312, 20.559332, 32.530598]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 4}`
  - `SensorID`: `{"49": 4}`
  - `Main_Damag`: `{"4": 4}`
  - `d_SensorID`: `{"PlanetLabs": 4}`

### `PT_20230917_FloodWater_AlMabni`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PT_20230917_FloodWater_AlMabni.shp`
- **Geometry / Count:** Polygon (77 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.437838, 32.430309, 20.519922, 32.508214]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 77}`
  - `Sensor_ID`: `{"49": 77}`
  - `Sensor_Dat`: `{"20230917": 77}`
  - `Water_Stat`: `{"1": 77}`
  - `Area_m2`: `{"1.26610461602e+03": 1, "4.25471907266e+03": 1, "4.97020547290e+03": 1, "9.57204437797e+02": 1, "1.28463866694e+03": 1, "2.54069632159e+02": 1, "1.79161512202e+02": 1, "8.29563350868e+02": 1, "6.70312503837e+02": 1, "2.81789620411e+04": 1, "1.00990362143e+03": 1, "3.70891329088e+02": 1}`
  - `Area_ha`: `{"1.26610461602e-01": 1, "4.25471907266e-01": 1, "4.97020547290e-01": 1, "9.57204437797e-02": 1, "1.28463866694e-01": 1, "2.54069632159e-02": 1, "1.79161512202e-02": 1, "8.29563350868e-02": 1, "6.70312503837e-02": 1, "2.81789620411e+00": 1, "1.00990362143e-01": 1, "3.70891329088e-02": 1}`

### `PT_20230917_FloodWater_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/PT_20230917_FloodWater_Tocra.shp`
- **Geometry / Count:** Polygon (11 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.529728, 32.510623, 20.591589, 32.545865]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 11}`
  - `Sensor_ID`: `{"49": 11}`
  - `Sensor_Dat`: `{"20230917": 11}`
  - `Water_Stat`: `{"1": 11}`
  - `Area_m2`: `{"4.50520204306e+04": 1, "1.18217358049e+03": 1, "6.31672681073e+03": 1, "4.66373403777e+02": 1, "8.27776351646e+02": 1, "2.12641921082e+03": 1, "5.84858859120e+02": 1, "6.20421323368e+02": 1, "1.32646326861e+04": 1, "4.06860970102e+03": 1, "5.67501170562e+02": 1}`
  - `Area_ha`: `{"4.50520204306e+00": 1, "1.18217358049e-01": 1, "6.31672681073e-01": 1, "4.66373403777e-02": 1, "8.27776351646e-02": 1, "2.12641921082e-01": 1, "5.84858859120e-02": 1, "6.20421323368e-02": 1, "1.32646326861e+00": 1, "4.06860970102e-01": 1, "5.67501170562e-02": 1}`

### `S2_20230912_AffectedInfrastructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/S2_20230912_AffectedInfrastructure_Derna.shp`
- **Geometry / Count:** Point (8 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.577038, 32.659456, 22.652217, 32.766848]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu`
- **Key attribute distributions:**
  - `SiteID`: `{"22": 5, "48": 2, "49": 1}`
  - `SensorDate`: `{"20230912": 8}`
  - `SensorID`: `{"44": 8}`
  - `Confidence`: `{"4": 8}`
  - `FieldValid`: `{"0": 8}`
  - `Main_Damag`: `{"13": 8}`

### `S2_20230912_AffectedStructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/S2_20230912_AffectedStructure_Derna.shp`
- **Geometry / Count:** Point (2180 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.626468, 32.751865, 22.653667, 32.773737]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 2180}`
  - `SensorID`: `{"44": 2180}`
  - `Main_Damag`: `{"13": 2180}`
  - `d_SensorID`: `{"Sentinel-2": 2180}`

### `S2_20230912_AnalysisExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/S2_20230912_AnalysisExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.622385, 32.744461, 22.6598, 32.778413]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, Area_ha`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 1}`
  - `SensorID`: `{"44": 1}`
  - `Area_m2`: `{"1.19081663310e+07": 1}`
  - `GlobalID`: `{"{69C98F8F-D656-46B8-A759-1D3FC4F46058}": 1}`
  - `StaffID`: `{"18": 1}`
  - `EventCode`: `{"Fl20230912LBY": 1}`

### `S2_20230912_CloudObstruction_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/S2_20230912_CloudObstruction_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.56467, 32.690966, 22.725467, 32.803811]`
- **Fields:** `Confidence, SensorDate, SensorID, FieldValid, Notes, Area_m2, GlobalID, StaffID, EventCode, Shape_Leng, Shape_Area, Area_ha, Staff_ID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 1}`
  - `SensorID`: `{"44": 1}`
  - `Area_m2`: `{"2.78274375021e+07": 1}`
  - `Shape_Area`: `{"2.67748869872e-03": 1}`
  - `Area_ha`: `{"2.78274e+03": 1}`

### `S2_20230912_FloodExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-city-east-province-libya/FL20230912LBY_SHP/S2_20230912_FloodExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.626344, 32.749977, 22.654384, 32.774756]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"44": 1}`
  - `Sensor_Dat`: `{"20230912": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"3.15219392215e+06": 1}`
  - `Area_ha`: `{"3.15219392215e+02": 1}`

### `PHR_20230913_AffectedStructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PHR_20230913_AffectedStructure_Derna.shp`
- **Geometry / Count:** Point (2217 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.622788, 32.751865, 22.653667, 32.773737]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 2217}`
  - `SensorID`: `{"35": 2217}`
  - `Main_Damag`: `{"13": 2217}`
  - `d_SensorID`: `{"Pleiades": 2217}`

### `PHR_20230913_AnalysisExtent_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PHR_20230913_AnalysisExtent_Al_Tamimi.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.01973, 32.304061, 23.141618, 32.472386]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 1}`
  - `SensorID`: `{"35": 1}`
  - `Area_m2`: `{"1.46713223317e+08": 1}`
  - `GlobalID`: `{"{4BF776C3-4CC6-4B41-BA9C-73FEA285398A}": 1}`
  - `StaffID`: `{"219": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PHR_20230913_DamagedStructure_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PHR_20230913_DamagedStructure_Al_Tamimi.shp`
- **Geometry / Count:** Point (128 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.050874, 32.323127, 23.100592, 32.447172]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230913": 128}`
  - `SensorID`: `{"35": 128}`
  - `Main_Damag`: `{"13": 112, "4": 16}`
  - `d_SensorID`: `{"Pleiades": 128}`

### `PHR_20230913_FloodExtent_Al_Tamimi`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PHR_20230913_FloodExtent_Al_Tamimi.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[23.022546, 32.311578, 23.141617, 32.449047]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"35": 1}`
  - `Sensor_Dat`: `{"20230913": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"1.90559759831e+07": 1}`
  - `Area_ha`: `{"1.90559759831e+03": 1}`

### `PHR_20230913_FloodExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PHR_20230913_FloodExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.576261, 32.659028, 22.654384, 32.774756]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"44": 1}`
  - `Sensor_Dat`: `{"20230912": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"4.96311036745e+06": 1}`
  - `Area_ha`: `{"4.96311036745e+02": 1}`

### `PT_20230914_AnalysisExtent_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PT_20230914_AnalysisExtent_Bujarrar.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.514612, 32.474375, 20.563473, 32.502937]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, Shape_Leng, Shape_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230914": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"1.18395318848e+07": 1}`
  - `GlobalID`: `{"{98327A0F-D7A3-4358-B699-EC1030A48024}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230914_CloudObstruction_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PT_20230914_CloudObstruction_Bujarrar.shp`
- **Geometry / Count:** Polygon (12 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.516719, 32.47609, 20.553863, 32.499249]`
- **Fields:** `Confidence, SensorDate, SensorID, FieldValid, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, Staff_ID, Shape_Leng, Shape_Area, d_Confiden, d_SensorID, d_FieldVal, d_StaffID`
- **Key attribute distributions:**
  - `SensorID`: `{"0": 12}`
  - `Area_m2`: `{"1.14908072014e+05": 1, "2.35271119341e+05": 1, "1.81423300080e+05": 1, "3.83726564997e+04": 1, "8.22600752060e+04": 1, "1.80293897273e+05": 1, "5.41940066439e+03": 1, "2.64346557464e+04": 1, "7.98668441847e+03": 1, "4.43850051110e+03": 1, "1.94589300987e+03": 1, "2.39093169807e+04": 1}`
  - `Area_ha`: `{"1.14908e+01": 1, "2.35271e+01": 1, "1.81423e+01": 1, "3.83727e+00": 1, "8.22601e+00": 1, "1.80294e+01": 1, "5.41940e-01": 1, "2.64347e+00": 1, "7.98668e-01": 1, "4.43850e-01": 1, "1.94589e-01": 1, "2.39093e+00": 1}`
  - `Shape_Area`: `{"1.10256130090e-05": 1, "2.25740991531e-05": 1, "1.74062664029e-05": 1, "3.68180889769e-06": 1, "7.89289169859e-06": 1, "1.72981770480e-05": 1, "5.19966629281e-07": 1, "2.53614739921e-06": 1, "7.66253346737e-07": 1, "4.25835928905e-07": 1, "1.86674968525e-07": 1, "2.29363009141e-06": 1}`

### `PT_20230914_FloodWater_Bujarrar`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PT_20230914_FloodWater_Bujarrar.shp`
- **Geometry / Count:** Polygon (34 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.508459, 32.491183, 20.577557, 32.522178]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, Shape_Leng, Shape_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 34}`
  - `Sensor_ID`: `{"49": 34}`
  - `Sensor_Dat`: `{"20230914": 34}`
  - `Water_Stat`: `{"1": 34}`
  - `Area_m2`: `{"2.34952146583e+04": 1, "2.53861516391e+03": 1, "2.58992960465e+03": 1, "3.12094127311e+03": 1, "3.74663233414e+03": 1, "1.09751837837e+04": 1, "7.88912157106e+02": 1, "2.34815393802e+05": 1, "5.11527706347e+02": 1, "2.55798878855e+03": 1, "3.46380290354e+03": 1, "6.12937428364e+02": 1}`
  - `Area_ha`: `{"2.34952146583e+00": 1, "2.53861516391e-01": 1, "2.58992960465e-01": 1, "3.12094127311e-01": 1, "3.74663233414e-01": 1, "1.09751837837e+00": 1, "7.88912157106e-02": 1, "2.34815393802e+01": 1, "5.11527706347e-02": 1, "2.55798878855e-01": 1, "3.46380290354e-01": 1, "6.12937428364e-02": 1}`

### `PT_20230917_AnalysisExtent_AlMabni`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PT_20230917_AnalysisExtent_AlMabni.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.430666, 32.420108, 20.524105, 32.511564]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"4.30740752394e+07": 1}`
  - `GlobalID`: `{"{CE750E0C-0B03-4166-82CC-E6C624E49826}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230917_AnalysisExtent_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PT_20230917_AnalysisExtent_Tocra.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.513223, 32.485357, 20.624848, 32.553034]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, Area_ha, SHAPE_Leng, SHAPE_Area, d_SensorID, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 1}`
  - `SensorID`: `{"49": 1}`
  - `Area_m2`: `{"4.41476133778e+07": 1}`
  - `GlobalID`: `{"{7830BEE1-70D5-4609-ACD0-F6586B103A58}": 1}`
  - `StaffID`: `{"55": 1}`
  - `EventCode`: `{"FL20230912LBY": 1}`

### `PT_20230917_DamageSites_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PT_20230917_DamageSites_Tocra.shp`
- **Geometry / Count:** Point (4 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.557678, 32.530312, 20.559332, 32.530598]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230917": 4}`
  - `SensorID`: `{"49": 4}`
  - `Main_Damag`: `{"4": 4}`
  - `d_SensorID`: `{"PlanetLabs": 4}`

### `PT_20230917_FloodWater_AlMabni`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PT_20230917_FloodWater_AlMabni.shp`
- **Geometry / Count:** Polygon (77 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.437838, 32.430309, 20.519922, 32.508214]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 77}`
  - `Sensor_ID`: `{"49": 77}`
  - `Sensor_Dat`: `{"20230917": 77}`
  - `Water_Stat`: `{"1": 77}`
  - `Area_m2`: `{"1.26610461602e+03": 1, "4.25471907266e+03": 1, "4.97020547290e+03": 1, "9.57204437797e+02": 1, "1.28463866694e+03": 1, "2.54069632159e+02": 1, "1.79161512202e+02": 1, "8.29563350868e+02": 1, "6.70312503837e+02": 1, "2.81789620411e+04": 1, "1.00990362143e+03": 1, "3.70891329088e+02": 1}`
  - `Area_ha`: `{"1.26610461602e-01": 1, "4.25471907266e-01": 1, "4.97020547290e-01": 1, "9.57204437797e-02": 1, "1.28463866694e-01": 1, "2.54069632159e-02": 1, "1.79161512202e-02": 1, "8.29563350868e-02": 1, "6.70312503837e-02": 1, "2.81789620411e+00": 1, "1.00990362143e-01": 1, "3.70891329088e-02": 1}`

### `PT_20230917_FloodWater_Tocra`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/PT_20230917_FloodWater_Tocra.shp`
- **Geometry / Count:** Polygon (11 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[20.529728, 32.510623, 20.591589, 32.545865]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"2": 11}`
  - `Sensor_ID`: `{"49": 11}`
  - `Sensor_Dat`: `{"20230917": 11}`
  - `Water_Stat`: `{"1": 11}`
  - `Area_m2`: `{"4.50520204306e+04": 1, "1.18217358049e+03": 1, "6.31672681073e+03": 1, "4.66373403777e+02": 1, "8.27776351646e+02": 1, "2.12641921082e+03": 1, "5.84858859120e+02": 1, "6.20421323368e+02": 1, "1.32646326861e+04": 1, "4.06860970102e+03": 1, "5.67501170562e+02": 1}`
  - `Area_ha`: `{"4.50520204306e+00": 1, "1.18217358049e-01": 1, "6.31672681073e-01": 1, "4.66373403777e-02": 1, "8.27776351646e-02": 1, "2.12641921082e-01": 1, "5.84858859120e-02": 1, "6.20421323368e-02": 1, "1.32646326861e+00": 1, "4.06860970102e-01": 1, "5.67501170562e-02": 1}`

### `S2_20230912_AffectedInfrastructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/S2_20230912_AffectedInfrastructure_Derna.shp`
- **Geometry / Count:** Point (8 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.577038, 32.659456, 22.652217, 32.766848]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu`
- **Key attribute distributions:**
  - `SiteID`: `{"22": 5, "48": 2, "49": 1}`
  - `SensorDate`: `{"20230912": 8}`
  - `SensorID`: `{"44": 8}`
  - `Confidence`: `{"4": 8}`
  - `FieldValid`: `{"0": 8}`
  - `Main_Damag`: `{"13": 8}`

### `S2_20230912_AffectedStructure_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/S2_20230912_AffectedStructure_Derna.shp`
- **Geometry / Count:** Point (2180 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.626468, 32.751865, 22.653667, 32.773737]`
- **Fields:** `SiteID, SensorDate, SensorID, Confidence, FieldValid, Settlement, Notes, Main_Damag, Grouped_Da, StaffID, EventCode, ImageID_Nu, d_SiteID, d_SensorID, d_Confiden, d_FieldVal, d_Main_Dam, d_Grouped_, d_StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 2180}`
  - `SensorID`: `{"44": 2180}`
  - `Main_Damag`: `{"13": 2180}`
  - `d_SensorID`: `{"Sentinel-2": 2180}`

### `S2_20230912_AnalysisExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/S2_20230912_AnalysisExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.622385, 32.744461, 22.6598, 32.778413]`
- **Fields:** `SensorDate, SensorID, Notes, Area_m2, GlobalID, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, Area_ha`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 1}`
  - `SensorID`: `{"44": 1}`
  - `Area_m2`: `{"1.19081663310e+07": 1}`
  - `GlobalID`: `{"{69C98F8F-D656-46B8-A759-1D3FC4F46058}": 1}`
  - `StaffID`: `{"18": 1}`
  - `EventCode`: `{"Fl20230912LBY": 1}`

### `S2_20230912_CloudObstruction_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/S2_20230912_CloudObstruction_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.56467, 32.690966, 22.725467, 32.803811]`
- **Fields:** `Confidence, SensorDate, SensorID, FieldValid, Notes, Area_m2, GlobalID, StaffID, EventCode, Shape_Leng, Shape_Area, Area_ha, Staff_ID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20230912": 1}`
  - `SensorID`: `{"44": 1}`
  - `Area_m2`: `{"2.78274375021e+07": 1}`
  - `Shape_Area`: `{"2.67748869872e-03": 1}`
  - `Area_ha`: `{"2.78274e+03": 1}`

### `S2_20230912_FloodExtent_Derna`
- **Source:** `data/extracted/FL20230912LBY_flood-impact-assessment-in-derna-dams-east-province-libya/FL20230912LBY_SHP/S2_20230912_FloodExtent_Derna.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[22.626344, 32.749977, 22.654384, 32.774756]`
- **Fields:** `Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode, SHAPE_Leng, SHAPE_Area, d_Water_Cl, d_Sensor_I, d_Confiden, d_Field_Va, d_Water_St, d_SenorID_, d_StaffID`
- **Key attribute distributions:**
  - `Water_Clas`: `{"1": 1}`
  - `Sensor_ID`: `{"44": 1}`
  - `Sensor_Dat`: `{"20230912": 1}`
  - `Water_Stat`: `{"1": 1}`
  - `Area_m2`: `{"3.15219392215e+06": 1}`
  - `Area_ha`: `{"3.15219392215e+02": 1}`

### `VIIRS_20240905_20240909_AnalysisExtent_NGA`
- **Source:** `data/extracted/FL20240902NGA_satellite-detected-water-extents-from-5-to-9-september-2024-over-nigeria/FL20240902NGA_SHP/VIIRS_20240905_20240909_AnalysisExtent_NGA.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[2.668534, 4.273007, 14.678816, 13.894419]`
- **Fields:** `SensorDate, Notes, Area_m2, GlobalID, EventCode, SHAPE_Leng, SHAPE_Area, Area_ha, Sensor_ID, StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20240909": 1}`
  - `Area_m2`: `{"9.09972011615e+05": 1}`
  - `GlobalID`: `{"{790EB544-725C-46A5-B3B5-B0C9FD75513E}": 1}`
  - `EventCode`: `{"FL20240902NGA": 1}`
  - `SHAPE_Leng`: `{"4.79591642905e+01": 1}`
  - `SHAPE_Area`: `{"7.50021234675e+01": 1}`

### `VIIRS_20240905_20240909_CloudObstruction_NGA`
- **Source:** `data/extracted/FL20240902NGA_satellite-detected-water-extents-from-5-to-9-september-2024-over-nigeria/FL20240902NGA_SHP/VIIRS_20240905_20240909_CloudObstruction_NGA.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[2.694228, 4.273668, 14.671572, 13.742244]`
- **Fields:** `Notes, GlobalID, Shape_Leng, Shape_Area, Staff_ID, Confidence, SensorDate, SensorID, FieldValid, Area_m2, StaffID, EventCod, Area_ha`
- **Key attribute distributions:**
  - `Shape_Area`: `{"7.81327336933e+00": 1}`
  - `SensorDate`: `{"20240909": 1}`
  - `SensorID`: `{"NOAA-VIIRS": 1}`
  - `Area_m2`: `{"9.52336e+10": 1}`
  - `Area_ha`: `{"9.52336e+06": 1}`

### `VIIRS_20240905_20240909_MaximumFloodExtent_NGA`
- **Source:** `data/extracted/FL20240902NGA_satellite-detected-water-extents-from-5-to-9-september-2024-over-nigeria/FL20240902NGA_SHP/VIIRS_20240905_20240909_MaximumFloodExtent_NGA.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[2.707716, 4.452384, 14.674944, 13.893984]`
- **Fields:** `SHAPE_Leng, SHAPE_Area, Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode`
- **Key attribute distributions:**
  - `SHAPE_Area`: `{"1.15138786826e+00": 1}`
  - `Water_Clas`: `{"Flood Water": 1}`
  - `Sensor_ID`: `{"NOAA-VIIRS": 1}`
  - `Sensor_Dat`: `{"20240909": 1}`
  - `Water_Stat`: `{"New Water / Water Increase": 1}`
  - `Area_m2`: `{"1.39241e+10": 1}`

### `VIIRS_20240905_20240909_AnalysisExtent_NGA`
- **Source:** `data/extracted/FL20240902NGA_unosat-live-web-map-floods-in-nigeria-2024/FL20240902NGA_SHP/VIIRS_20240905_20240909_AnalysisExtent_NGA.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[2.668534, 4.273007, 14.678816, 13.894419]`
- **Fields:** `SensorDate, Notes, Area_m2, GlobalID, EventCode, SHAPE_Leng, SHAPE_Area, Area_ha, Sensor_ID, StaffID`
- **Key attribute distributions:**
  - `SensorDate`: `{"20240909": 1}`
  - `Area_m2`: `{"9.09972011615e+05": 1}`
  - `GlobalID`: `{"{790EB544-725C-46A5-B3B5-B0C9FD75513E}": 1}`
  - `EventCode`: `{"FL20240902NGA": 1}`
  - `SHAPE_Leng`: `{"4.79591642905e+01": 1}`
  - `SHAPE_Area`: `{"7.50021234675e+01": 1}`

### `VIIRS_20240905_20240909_CloudObstruction_NGA`
- **Source:** `data/extracted/FL20240902NGA_unosat-live-web-map-floods-in-nigeria-2024/FL20240902NGA_SHP/VIIRS_20240905_20240909_CloudObstruction_NGA.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[2.694228, 4.273668, 14.671572, 13.742244]`
- **Fields:** `Notes, GlobalID, Shape_Leng, Shape_Area, Staff_ID, Confidence, SensorDate, SensorID, FieldValid, Area_m2, StaffID, EventCod, Area_ha`
- **Key attribute distributions:**
  - `Shape_Area`: `{"7.81327336933e+00": 1}`
  - `SensorDate`: `{"20240909": 1}`
  - `SensorID`: `{"NOAA-VIIRS": 1}`
  - `Area_m2`: `{"9.52336e+10": 1}`
  - `Area_ha`: `{"9.52336e+06": 1}`

### `VIIRS_20240905_20240909_MaximumFloodExtent_NGA`
- **Source:** `data/extracted/FL20240902NGA_unosat-live-web-map-floods-in-nigeria-2024/FL20240902NGA_SHP/VIIRS_20240905_20240909_MaximumFloodExtent_NGA.shp`
- **Geometry / Count:** Polygon (1 features)
- **CRS:** EPSG:4326 (WGS 84) -> WGS84 bbox `[2.707716, 4.452384, 14.674944, 13.893984]`
- **Fields:** `SHAPE_Leng, SHAPE_Area, Water_Clas, Sensor_ID, Sensor_Dat, Confidence, Field_Vali, Water_Stat, Notes, Area_m2, Area_ha, SenorID_ol, StaffID, EventCode`
- **Key attribute distributions:**
  - `SHAPE_Area`: `{"1.15138786826e+00": 1}`
  - `Water_Clas`: `{"Flood Water": 1}`
  - `Sensor_ID`: `{"NOAA-VIIRS": 1}`
  - `Sensor_Dat`: `{"20240909": 1}`
  - `Water_Stat`: `{"New Water / Water Increase": 1}`
  - `Area_m2`: `{"1.39241e+10": 1}`
