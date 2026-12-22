/**
 * ============================================================================
 * africa_dam_flood_cascades_pipeline.js
 * ALL-IN-ONE SELF-CONTAINED GOOGLE EARTH ENGINE PIPELINE (STAGES 0-6)
 *
 * Comparative Cloud-Based Assessment of Extreme-Rainfall and Dam-Failure
 * Cascading Urban Flood Hazards in Semi-Arid Africa:
 *   1. NGA_MAIDUGURI_2024 : Maiduguri / Ngadda River Basin, Borno State, Nigeria
 *                           (Alau Dam breach, 10 September 2024)
 *   2. LBY_DERNA_2023     : Wadi Derna Basin & Derna City, Cyrenaica, Libya
 *                           (Storm Daniel & Abu Mansour / Al-Bilad Dam failures,
 *                            10-11 September 2023)
 *
 * ZERO require() DEPENDENCIES — copy & paste this single file into ONE script
 * in the GEE Code Editor.
 *
 * Quickstart:
 *   1. Set `GEE_ASSET_ROOT` below to your existing GEE project assets folder
 *      where you uploaded the 12 ZIPs from `data/processed/gee_upload/`
 *      (e.g., 'projects/ee-myproject/assets/africa_cascades').
 *   2. Choose `RUN_TARGET`: 'NGA_MAIDUGURI_2024', 'LBY_DERNA_2023', or 'ALL'.
 *   3. Toggle stages below (set `RUN_STAGE_4_VALIDATION = false` if you want
 *      to run Stages 0-3 & 5 BEFORE uploading the validation shapefiles).
 *   4. Set `ENABLE_EXPORTS = true` when ready to launch Drive export tasks
 *      (all outputs export to Drive folder 'africa-dam-flood-cascades').
 * ============================================================================
 */

// ============================================================================
// USER CONTROLS (EDIT ONLY THIS BLOCK)
// ============================================================================

var GEE_ASSET_ROOT = 'projects/omega-vigil-504106-f4/assets/africa_cascades';
var DRIVE_FOLDER   = 'africa-dam-flood-cascades';

// Study area selector: 'NGA_MAIDUGURI_2024', 'LBY_DERNA_2023', or 'ALL'
var RUN_TARGET = 'ALL';

// Stage switches (toggle individually for fast inspection or full batch run)
var RUN_STAGE_1_RAINFALL_RESERVOIR = true;
var RUN_STAGE_2_SUSCEPTIBILITY     = true;
var RUN_STAGE_3_FLOOD_DETECTION    = true;
var RUN_STAGE_4_VALIDATION         = true;
var RUN_STAGE_5_HOTSPOTS_EXPOSURE  = true;
var INCLUDE_OPEN_BUILDINGS         = true;  // Exported cleanly via Drive per sub-basin
var RENDER_MAP_AND_PRINT           = false;  // Set false for instant Tasks queuing without map tile load
var ENABLE_EXPORTS                 = true;  // Queues CSV + GeoTIFF tasks in Tasks tab

// ============================================================================
// STAGE 0 — CONFIGURATION, VERIFIED DAM COORDINATES & HYDROBASINS AOIs
// ============================================================================

var DATASETS = {
  chirps:        'UCSB-CHG/CHIRPS/DAILY',
  imerg:         'NASA/GPM_L3/IMERG_V07',
  s1:            'COPERNICUS/S1_GRD',
  s2:            'COPERNICUS/S2_SR_HARMONIZED',
  dem:           'COPERNICUS/DEM/GLO30',
  meritHydro:    'MERIT/Hydro/v1_0_1',
  hybasL10:      'WWF/HydroSHEDS/v1/Basins/hybas_10',
  hybasL12:      'WWF/HydroSHEDS/v1/Basins/hybas_12',
  worldCover:    'ESA/WorldCover/v200',
  jrcGsw:        'JRC/GSW1_4/GlobalSurfaceWater',
  openBuildings: 'GOOGLE/Research/open-buildings/v3/polygons',
  worldPop:      'WorldPop/GP/100m/pop',
  soilTexture:   'OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02'
};

var VALIDATION_ASSETS = {
  NGA_MAIDUGURI_2024: {
    copernicusEmsAoi:    GEE_ASSET_ROOT + '/EMSR753_maiduguri_aoi',
    copernicusEmsFlood:  GEE_ASSET_ROOT + '/EMSR753_maiduguri_flood',
    copernicusEmsDamage: GEE_ASSET_ROOT + '/EMSR753_maiduguri_damage'
  },
  LBY_DERNA_2023: {
    copernicusEmsAoi:    GEE_ASSET_ROOT + '/EMSR696_derna_aoi',
    copernicusEmsFlood:  GEE_ASSET_ROOT + '/EMSR696_derna_flood',
    copernicusEmsDamage: GEE_ASSET_ROOT + '/EMSR696_derna_damage',
    unosatPhrFlood:      GEE_ASSET_ROOT + '/FL20230912LBY_derna_phr_flood'
  }
};

var STUDY_AREAS = {
  NGA_MAIDUGURI_2024: {
    id: 'NGA_MAIDUGURI_2024',
    name: 'Maiduguri / Ngadda River Basin (Alau Dam, Nigeria)',
    country: 'Nigeria',
    countryIso3: 'NGA',
    eventTitle: 'Alau Dam Breach & Maiduguri Urban Flood (Sep 2024)',
    climaticRegime: 'Semi-arid Sahel (West African Monsoon)',
    hybasAsset: DATASETS.hybasL12,
    bbox: [12.98, 11.50, 13.45, 11.98],
    validationAoiBbox: [13.115377, 11.716951, 13.296228, 11.895680],
    hybasIds: null, // Optional: paste printed HYBAS_ID array here to lock exact sub-basins
    // Verified from EMSR753_AOI01_GRA_MONIT01_facilitiesL_v1 (Destroyed Alau Dam)
    dams: [
      { name: 'Alau Dam', lon: 13.2791, lat: 11.7229 }
    ],
    urbanCore: { name: 'Maiduguri', lon: 13.1510, lat: 11.8333 },
    reservoirBbox: [13.220, 11.635, 13.335, 11.735],
    dates: {
      peakDate:             '2024-09-10',
      rainEventStart:       '2024-09-01',
      rainEventEnd:         '2024-09-15',
      rainAntecedentStart:  '2024-08-01',
      s1PreStart:           '2024-06-01',
      s1PreEnd:             '2024-08-31',
      s1EventStart:         '2024-09-09',
      s1EventEnd:           '2024-09-25',
      s2PreStart:           '2024-05-01',
      s2PreEnd:             '2024-08-31',
      s2PostStart:          '2024-09-10',
      s2PostEnd:            '2024-10-10',
      reservoirSeriesStart: '2020-01-01',
      reservoirSeriesEnd:   '2024-12-31',
      climStartYear:        2001,
      climEndYear:          2023
    }
  },

  LBY_DERNA_2023: {
    id: 'LBY_DERNA_2023',
    name: 'Wadi Derna Basin & Derna City (Storm Daniel, Libya)',
    country: 'Libya',
    countryIso3: 'LBY',
    eventTitle: 'Storm Daniel & Twin-Dam Failure Flash Flood (Sep 2023)',
    climaticRegime: 'Semi-arid Mediterranean Coast (Medicane)',
    hybasAsset: DATASETS.hybasL12,
    bbox: [22.38, 32.52, 22.74, 32.82],
    validationAoiBbox: [22.519743, 32.656073, 22.687942, 32.807573],
    hybasIds: null,
    // Verified from EMSR696_AOI01_GRA_PRODUCT_facilitiesA/L_v1 (Destroyed dams)
    dams: [
      { name: 'Abu Mansour Dam (Upper)', lon: 22.5771, lat: 32.6594 },
      { name: 'Al-Bilad Dam (Lower)',    lon: 22.6314, lat: 32.7531 }
    ],
    urbanCore: { name: 'Derna City', lon: 22.6391, lat: 32.7648 },
    reservoirBbox: [22.545, 32.625, 22.605, 32.670],
    dates: {
      peakDate:             '2023-09-11',
      rainEventStart:       '2023-09-09',
      rainEventEnd:         '2023-09-13',
      rainAntecedentStart:  '2023-08-10',
      s1PreStart:           '2023-06-01',
      s1PreEnd:             '2023-09-08',
      s1EventStart:         '2023-09-11',
      s1EventEnd:           '2023-09-25',
      s2PreStart:           '2023-07-01',
      s2PreEnd:             '2023-09-08',
      s2PostStart:          '2023-09-12',
      s2PostEnd:            '2023-10-05',
      reservoirSeriesStart: '2020-01-01',
      reservoirSeriesEnd:   '2024-03-01',
      climStartYear:        2001,
      climEndYear:          2022
    }
  }
};

function getDamPoints(key) {
  var cfg = STUDY_AREAS[key];
  return ee.FeatureCollection(cfg.dams.map(function(d) {
    return ee.Feature(ee.Geometry.Point([d.lon, d.lat]), {
      name: d.name,
      study_area: cfg.id
    });
  }));
}

function getStudyAreaBasins(key) {
  var cfg = STUDY_AREAS[key];
  var bboxGeom = ee.Geometry.Rectangle(cfg.bbox);
  var valAoiGeom = ee.Geometry.Rectangle(cfg.validationAoiBbox);
  var rawBasins = ee.FeatureCollection(cfg.hybasAsset).filterBounds(bboxGeom);

  var basins;
  if (cfg.hybasIds && cfg.hybasIds.length > 0) {
    basins = rawBasins.filter(ee.Filter.inList('HYBAS_ID', cfg.hybasIds));
  } else {
    var damsGeom = getDamPoints(key).geometry();
    basins = rawBasins.map(function(f) {
      var c = f.geometry().centroid(100);
      var keep = ee.List([
        c.intersects(bboxGeom, 100),
        f.geometry().intersects(valAoiGeom, 100),
        f.geometry().intersects(damsGeom, 100)
      ]).contains(true);
      return f.set('_keep_aoi', keep);
    }).filter(ee.Filter.eq('_keep_aoi', true));
  }

  return {
    config: cfg,
    bbox: bboxGeom,
    validationAoiBbox: valAoiGeom,
    reservoirGeom: ee.Geometry.Rectangle(cfg.reservoirBbox),
    basins: basins,
    aoi: basins.geometry().dissolve(100),
    dams: getDamPoints(key)
  };
}

// ============================================================================
// SHARED HELPERS (NORMALIZATION & SENTINEL-2 CLOUD/INDEX MASKING)
// ============================================================================

function safeNum(dict, key) {
  return ee.Number(ee.Algorithms.If(dict.get(key), dict.get(key), 0));
}

function normRange(img, minVal, maxVal) {
  return img.subtract(minVal).divide(maxVal - minVal).clamp(0, 1).toFloat();
}

function normInverse(img, minVal, maxVal) {
  return ee.Image(1).subtract(normRange(img, minVal, maxVal)).clamp(0, 1).toFloat();
}

function maskAndIndexS2(img) {
  var scl = img.select('SCL');
  var clearScl = scl.neq(0).and(scl.neq(1)).and(scl.neq(3))
    .and(scl.neq(8)).and(scl.neq(9)).and(scl.neq(10)).and(scl.neq(11));
  var qa = img.select('QA60');
  var clearQa = qa.bitwiseAnd(1 << 10).eq(0).and(qa.bitwiseAnd(1 << 11).eq(0));

  var s = img.select(['B2', 'B3', 'B4', 'B8', 'B11', 'B12']).multiply(0.0001).toFloat();
  var mndwi = s.normalizedDifference(['B3', 'B11']).rename('MNDWI').toFloat();
  var ndwi  = s.normalizedDifference(['B3', 'B8']).rename('NDWI').toFloat();
  var ndvi  = s.normalizedDifference(['B8', 'B4']).rename('NDVI').toFloat();
  var ndti  = s.normalizedDifference(['B4', 'B3']).rename('NDTI').toFloat();
  var bsi   = s.expression(
    '((SWIR1 + RED) - (NIR + BLUE)) / ((SWIR1 + RED) + (NIR + BLUE) + 0.0001)',
    { SWIR1: s.select('B11'), RED: s.select('B4'), NIR: s.select('B8'), BLUE: s.select('B2') }
  ).rename('BSI').toFloat();

  return s.addBands([mndwi, ndwi, ndvi, ndti, bsi])
    .updateMask(clearScl.and(clearQa))
    .copyProperties(img, ['system:time_start', 'CLOUDY_PIXEL_PERCENTAGE']);
}

// ============================================================================
// STAGE 1 — RAINFALL TRIGGER (CHIRPS + IMERG) & RESERVOIR MNDWI DYNAMICS
// ============================================================================

function runStage1(sa) {
  var cfg = sa.config;
  var aoi = sa.aoi;
  var d = cfg.dates;
  var peakDate = ee.Date(d.peakDate);
  var eventStart = ee.Date(d.rainEventStart);
  var eventEnd = ee.Date(d.rainEventEnd);
  var antStart = ee.Date(d.rainAntecedentStart);

  // --- 1A. CHIRPS Daily & Multi-Year Climatology ---
  var chirps = ee.ImageCollection(DATASETS.chirps).select('precipitation');
  var rainEventCol = chirps.filterDate(eventStart, eventEnd);
  var rainEventTotal = rainEventCol.sum().rename('chirps_event_mm').toFloat();
  var rainPeak1d = rainEventCol.max().rename('chirps_max1d_mm').toFloat();
  var rain3d = chirps.filterDate(peakDate.advance(-2, 'day'), peakDate.advance(1, 'day'))
    .sum().rename('chirps_3d_mm').toFloat();
  var rain7d = chirps.filterDate(peakDate.advance(-6, 'day'), peakDate.advance(1, 'day'))
    .sum().rename('chirps_7d_mm').toFloat();
  var rain30d = chirps.filterDate(peakDate.advance(-29, 'day'), peakDate.advance(1, 'day'))
    .sum().rename('chirps_30d_mm').toFloat();
  var rainAntecedent = chirps.filterDate(antStart, eventStart)
    .sum().rename('chirps_antecedent_mm').toFloat();

  var startMonth = eventStart.get('month');
  var startDay = eventStart.get('day');
  var eventDays = eventEnd.difference(eventStart, 'day');
  var years = ee.List.sequence(d.climStartYear, d.climEndYear);

  var climEventCol = ee.ImageCollection.fromImages(years.map(function(yr) {
    var w0 = ee.Date.fromYMD(ee.Number(yr), startMonth, startDay);
    return chirps.filterDate(w0, w0.advance(eventDays, 'day')).sum().toFloat();
  }));
  var climMean = climEventCol.mean().rename('chirps_clim_mean_mm').toFloat();
  var climStd  = climEventCol.reduce(ee.Reducer.stdDev()).rename('chirps_clim_std_mm').toFloat();
  var rainZScore = rainEventTotal.subtract(climMean).divide(climStd.max(1.0))
    .rename('chirps_zscore').toFloat();
  var rainPctNormal = rainEventTotal.divide(climMean.max(0.5)).multiply(100)
    .rename('chirps_pct_normal').toFloat();

  var peakMonth = peakDate.get('month');
  var peakDay = peakDate.get('day');
  var clim30dCol = ee.ImageCollection.fromImages(years.map(function(yr) {
    var e1 = ee.Date.fromYMD(ee.Number(yr), peakMonth, peakDay).advance(1, 'day');
    return chirps.filterDate(e1.advance(-30, 'day'), e1).sum().toFloat();
  }));
  var rain30dZScore = rain30d.subtract(clim30dCol.mean())
    .divide(clim30dCol.reduce(ee.Reducer.stdDev()).max(1.0))
    .rename('chirps_30d_zscore').toFloat();

  var chirpsDaily = ee.FeatureCollection(chirps.filterDate(antStart, eventEnd).map(function(img) {
    var st = img.reduceRegion({
      reducer: ee.Reducer.mean().combine({ reducer2: ee.Reducer.max(), sharedInputs: true }),
      geometry: aoi, scale: 5566, tileScale: 4, bestEffort: true
    });
    return ee.Feature(null, {
      study_area: cfg.id,
      date: img.date().format('YYYY-MM-dd'),
      chirps_mean_mm: st.get('precipitation_mean'),
      chirps_max_mm: st.get('precipitation_max')
    });
  }));

  // --- 1B. GPM IMERG v07 Sub-Daily Peak Intensity ---
  var imerg = ee.ImageCollection(DATASETS.imerg)
    .filterDate(eventStart, eventEnd).select('precipitation');
  var imergEventMm = imerg.map(function(i) { return i.multiply(0.5).toFloat(); })
    .sum().rename('imerg_event_mm').toFloat();
  var imergMaxRate = imerg.max().rename('imerg_max_rate_mmhr').toFloat();
  var imergPeak48h = ee.ImageCollection(DATASETS.imerg)
    .filterDate(peakDate.advance(-1, 'day'), peakDate.advance(1, 'day'))
    .select('precipitation').map(function(i) { return i.multiply(0.5).toFloat(); })
    .sum().rename('imerg_peak48h_mm').toFloat();

  var nDays = eventEnd.difference(eventStart, 'day').round();
  var imergDaily = ee.FeatureCollection(ee.List.sequence(0, nDays.subtract(1)).map(function(off) {
    var d0 = eventStart.advance(ee.Number(off), 'day');
    var dayCol = imerg.filterDate(d0, d0.advance(1, 'day'));
    var st = ee.Image.cat([
      dayCol.map(function(i) { return i.multiply(0.5); }).sum().rename('imerg_mm'),
      dayCol.max().rename('imerg_mmhr')
    ]).reduceRegion({
      reducer: ee.Reducer.mean().combine({ reducer2: ee.Reducer.max(), sharedInputs: true }),
      geometry: aoi, scale: 11132, tileScale: 4, bestEffort: true
    });
    return ee.Feature(null, {
      study_area: cfg.id,
      date: d0.format('YYYY-MM-dd'),
      imerg_mean_mm: st.get('imerg_mm_mean'),
      imerg_max_mm: st.get('imerg_mm_max'),
      imerg_peak_rate_mmhr: st.get('imerg_mmhr_max')
    });
  }));

  var rainfallImage = ee.Image.cat([
    rainEventTotal, rainPeak1d, rain3d, rain7d, rain30d, rainAntecedent,
    climMean, climStd, rainZScore, rainPctNormal, rain30dZScore,
    imergEventMm, imergMaxRate, imergPeak48h
  ]).clip(aoi).toFloat();

  var basinRainfall = rainfallImage.reduceRegions({
    collection: sa.basins, reducer: ee.Reducer.mean(), scale: 5566, tileScale: 4
  }).map(function(f) { return f.set('study_area', cfg.id); });

  var headlineStats = rainfallImage.reduceRegion({
    reducer: ee.Reducer.mean().combine({ reducer2: ee.Reducer.max(), sharedInputs: true }),
    geometry: aoi, scale: 5566, tileScale: 4, bestEffort: true
  });

  // --- 1C. Pre-Breach & Post-Breach Reservoir Dynamics (Sentinel-2 MNDWI) ---
  var resGeom = sa.reservoirGeom;
  var resBoxKm2 = resGeom.area(10).divide(1e6);
  var s2Res = ee.ImageCollection(DATASETS.s2)
    .filterBounds(resGeom)
    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 60))
    .map(maskAndIndexS2);

  function summarizeReservoirWindow(w0, w1, cadence) {
    var col = s2Res.filterDate(w0, w1);
    var nImgs = col.size();
    return ee.Algorithms.If(nImgs.gt(0), (function() {
      var med = col.median().clip(resGeom);
      var mndwi = med.select('MNDWI');
      var ndwi = med.select('NDWI');
      var valid = mndwi.mask().gt(0);
      var pxKm2 = ee.Image.pixelArea().divide(1e6);
      var st = ee.Image.cat([
        valid.multiply(pxKm2).rename('valid_km2'),
        mndwi.gt(0.0).and(valid).multiply(pxKm2).rename('water_mndwi0_km2'),
        mndwi.gt(0.10).and(ndwi.gt(-0.05)).and(valid).multiply(pxKm2).rename('water_strict_km2')
      ]).reduceRegion({
        reducer: ee.Reducer.sum(), geometry: resGeom, scale: 20, maxPixels: 1e8, tileScale: 4
      });
      var validKm2 = safeNum(st, 'valid_km2');
      return ee.Feature(null, {
        study_area: cfg.id, cadence: cadence,
        window_start: w0.format('YYYY-MM-dd'), window_end: w1.format('YYYY-MM-dd'),
        n_scenes: nImgs, valid_frac: validKm2.divide(resBoxKm2),
        water_mndwi0_km2: safeNum(st, 'water_mndwi0_km2'),
        water_strict_km2: safeNum(st, 'water_strict_km2')
      });
    })(), ee.Feature(null, {
      study_area: cfg.id, cadence: cadence,
      window_start: w0.format('YYYY-MM-dd'), window_end: w1.format('YYYY-MM-dd'),
      n_scenes: 0, valid_frac: 0, water_mndwi0_km2: null, water_strict_km2: null
    }));
  }

  var startAll = ee.Date(d.reservoirSeriesStart);
  var nMonths = ee.Date(d.reservoirSeriesEnd).difference(startAll, 'month').floor();
  var reservoirMonthly = ee.FeatureCollection(ee.List.sequence(0, nMonths.subtract(1)).map(function(m) {
    var w0 = startAll.advance(ee.Number(m), 'month');
    return summarizeReservoirWindow(w0, w0.advance(1, 'month'), 'monthly');
  }));

  var biStart = peakDate.advance(-180, 'day');
  var reservoirBiweekly = ee.FeatureCollection(ee.List.sequence(0, 20).map(function(k) {
    var w0 = biStart.advance(ee.Number(k).multiply(15), 'day');
    return summarizeReservoirWindow(w0, w0.advance(15, 'day'), 'biweekly');
  }));

  return {
    rainfallImage: rainfallImage,
    chirpsDaily: chirpsDaily,
    imergDaily: imergDaily,
    basinRainfall: basinRainfall,
    headlineStats: headlineStats,
    reservoirMonthly: reservoirMonthly,
    reservoirBiweekly: reservoirBiweekly,
    preBreachMndwi: s2Res.filterDate(peakDate.advance(-45, 'day'), peakDate).median().select('MNDWI').clip(resGeom),
    postBreachMndwi: s2Res.filterDate(peakDate.advance(1, 'day'), peakDate.advance(45, 'day')).median().select('MNDWI').clip(resGeom)
  };
}

// ============================================================================
// STAGE 2 — WATERSHED RUNOFF-CONVERGENCE & CASCADING SUSCEPTIBILITY (CRFCI)
// ============================================================================

var CRFCI_WEIGHTS = {
  hand: 0.24, convergence: 0.18, damCorridor: 0.20,
  runoffCover: 0.14, soilRunoff: 0.09, rainTrigger: 0.15
};

function runStage2(sa, stage1Res) {
  var cfg = sa.config;
  var aoi = sa.aoi;

  // Copernicus DEM GLO-30 with explicit 30 m default projection before slope
  var demCol = ee.ImageCollection(DATASETS.dem).filterBounds(aoi.buffer(5000)).select('DEM');
  var dem = demCol.mosaic().setDefaultProjection(demCol.first().projection()).rename('dem_m').toFloat();
  var slopeDeg = ee.Terrain.slope(dem).rename('slope_deg').toFloat();
  var slopeRad = slopeDeg.multiply(Math.PI / 180.0);

  // MERIT Hydro v1.0.1 -> HAND, TWI, SPI
  var merit = ee.Image(DATASETS.meritHydro);
  var hand = merit.select('hnd').rename('hand_m').toFloat();
  var upa  = merit.select('upa').max(0.0081).rename('upa_km2').toFloat();
  var sca  = upa.multiply(1e6).divide(90.0);
  var tanB = slopeRad.tan().max(0.005);
  var twi  = sca.divide(tanB).log().rename('twi').toFloat();
  var spi  = sca.multiply(tanB).add(1.0).log().rename('spi').toFloat();

  var fHand = normInverse(hand, 0, 15).rename('f_hand').toFloat();
  var fTwi  = normRange(twi, 5, 18).toFloat();
  var fSpi  = normRange(spi, 3, 14).toFloat();
  var fConv = fTwi.max(fSpi).multiply(0.6).add(fTwi.add(fSpi).multiply(0.2))
    .clamp(0, 1).rename('f_convergence').toFloat();

  // ESA WorldCover runoff potential & OpenLandMap soil texture runoff proxy
  var wc = ee.ImageCollection(DATASETS.worldCover).first().select('Map');
  var fCover = wc.remap(
    [10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100],
    [0.25, 0.45, 0.45, 0.55, 0.95, 0.78, 0.50, 0.90, 0.30, 0.25, 0.40], 0.50
  ).rename('f_runoff_cover').toFloat();

  var soil = ee.Image(DATASETS.soilTexture).select('b0');
  var fSoil = soil.remap(
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    [0.95, 0.90, 0.85, 0.78, 0.75, 0.68, 0.58, 0.60, 0.42, 0.55, 0.30, 0.20], 0.55
  ).unmask(0.55).rename('f_soil_runoff').toFloat();

  // Ultra-fast O(1) pixelwise downstream dam-corridor proximity factor:
  // Combines exact metric distance from dam breach point(s), downstream elevation
  // gate (strictly 0 above dam crest + 5 m), and MERIT Hydro HAND valley-floor
  // confinement — avoids cumulativeCost's 50 km per-tile solver bottleneck while
  // preserving identical valley-corridor exponential decay.
  var damElevStats = dem.reduceRegions({
    collection: sa.dams, reducer: ee.Reducer.mean(), scale: 30, tileScale: 4
  });
  var maxDamElev = ee.Number(ee.Algorithms.If(
    damElevStats.aggregate_max('mean'), damElevStats.aggregate_max('mean'), 500
  ));
  var ll = ee.Image.pixelLonLat();
  var damDistList = cfg.dams.map(function(damPt) {
    var cosLat = Math.cos(damPt.lat * Math.PI / 180.0);
    var dx = ll.select('longitude').subtract(damPt.lon).multiply(111320.0 * cosLat);
    var dy = ll.select('latitude').subtract(damPt.lat).multiply(110574.0);
    return dx.pow(2).add(dy.pow(2)).sqrt().rename('dam_dist_m').toFloat();
  });
  var damDistM = ee.ImageCollection(damDistList).min().rename('dam_dist_m').toFloat();
  var decayM = (cfg.id === 'LBY_DERNA_2023') ? 10000.0 : 18000.0;
  var valleyConfinement = ee.Image(1.0).divide(ee.Image(1.0).add(hand.max(0).divide(8.0)));
  var fDam = damDistM.multiply(-1.0).divide(decayM).exp()
    .multiply(valleyConfinement)
    .where(dem.gt(maxDamElev.add(5.0)), 0.0)
    .clamp(0, 1).rename('f_dam_corridor').toFloat();

  // Event rainfall trigger factor (uses Stage 1 CHIRPS z-score if available)
  var fRain = stage1Res
    ? normRange(stage1Res.rainfallImage.select('chirps_zscore').unmask(0), 0.0, 5.0)
        .rename('f_rain_trigger').toFloat()
    : ee.Image(0.5).rename('f_rain_trigger').toFloat();

  var wStatic = CRFCI_WEIGHTS.hand + CRFCI_WEIGHTS.convergence +
    CRFCI_WEIGHTS.damCorridor + CRFCI_WEIGHTS.runoffCover + CRFCI_WEIGHTS.soilRunoff;

  var crfciStatic = fHand.multiply(CRFCI_WEIGHTS.hand)
    .add(fConv.multiply(CRFCI_WEIGHTS.convergence))
    .add(fDam.multiply(CRFCI_WEIGHTS.damCorridor))
    .add(fCover.multiply(CRFCI_WEIGHTS.runoffCover))
    .add(fSoil.multiply(CRFCI_WEIGHTS.soilRunoff))
    .divide(wStatic).clamp(0, 1).rename('crfci_static').toFloat();

  var crfciCoupled = fHand.multiply(CRFCI_WEIGHTS.hand)
    .add(fConv.multiply(CRFCI_WEIGHTS.convergence))
    .add(fDam.multiply(CRFCI_WEIGHTS.damCorridor))
    .add(fCover.multiply(CRFCI_WEIGHTS.runoffCover))
    .add(fSoil.multiply(CRFCI_WEIGHTS.soilRunoff))
    .add(fRain.multiply(CRFCI_WEIGHTS.rainTrigger))
    .clamp(0, 1).rename('crfci_coupled').toFloat();

  var crfciClass = ee.Image(1)
    .where(crfciCoupled.gte(0.35), 2)
    .where(crfciCoupled.gte(0.55), 3)
    .where(crfciCoupled.gte(0.72), 4)
    .rename('crfci_class').toByte();

  var stack = ee.Image.cat([
    crfciStatic, crfciCoupled, crfciClass.toFloat(),
    hand, slopeDeg, twi, spi, fDam
  ]).clip(aoi).toFloat();

  var basinSummary = ee.Image.cat([
    crfciStatic, crfciCoupled, slopeDeg, hand, twi, spi, fDam,
    crfciClass.gte(3).rename('high_susc_frac').toFloat(),
    crfciClass.eq(4).rename('vhigh_susc_frac').toFloat()
  ]).clip(aoi).reduceRegions({
    collection: sa.basins, reducer: ee.Reducer.mean(), scale: 90, tileScale: 6
  }).map(function(f) {
    return f.set({ study_area: cfg.id, basin_area_km2: f.geometry().area(100).divide(1e6) });
  });

  return {
    dem: dem.clip(aoi),
    slopeDeg: slopeDeg.clip(aoi),
    hand: hand.clip(aoi),
    worldCover: wc.clip(aoi),
    crfciStatic: crfciStatic.clip(aoi),
    crfciCoupled: crfciCoupled.clip(aoi),
    crfciClass: crfciClass.clip(aoi),
    stack: stack,
    basinSummary: basinSummary
  };
}

// ============================================================================
// STAGE 3 — MULTI-SENSOR FLOOD & URBAN CASCADE DETECTION (S1 SAR + S2 HYBRID)
// ============================================================================

function computeBoundedOtsu(diffImg, bandName, region, scale, minB, maxB, fallback) {
  var histDict = diffImg.select(bandName).reduceRegion({
    reducer: ee.Reducer.histogram(60, 0.25),
    geometry: region, scale: scale, maxPixels: 1e7, tileScale: 4, bestEffort: true
  }).get(bandName);

  return ee.Number(ee.Algorithms.If(histDict, (function() {
    var h = ee.Dictionary(histDict);
    var counts = ee.Array(h.get('histogram'));
    var means  = ee.Array(h.get('bucketMeans'));
    var size   = means.length().get([0]);
    var total  = counts.reduce(ee.Reducer.sum(), [0]).get([0]);
    var sum    = means.multiply(counts).reduce(ee.Reducer.sum(), [0]).get([0]);
    var mean   = sum.divide(total);
    var bss = ee.Array(ee.List.sequence(1, size).map(function(i) {
      var aC = counts.slice(0, 0, i).reduce(ee.Reducer.sum(), [0]).get([0]);
      var aM = means.slice(0, 0, i).multiply(counts.slice(0, 0, i))
        .reduce(ee.Reducer.sum(), [0]).get([0]).divide(aC.max(1));
      var bC = total.subtract(aC);
      var bM = sum.subtract(aC.multiply(aM)).divide(bC.max(1));
      return aC.multiply(aM.subtract(mean).pow(2)).add(bC.multiply(bM.subtract(mean).pow(2)));
    }));
    return ee.Number(means.sort(bss).get([-1])).max(minB).min(maxB);
  })(), fallback));
}

function getS1Orbit(aoi, startDate, endDate, orbitPass) {
  return ee.ImageCollection(DATASETS.s1)
    .filterBounds(aoi).filterDate(startDate, endDate)
    .filter(ee.Filter.eq('instrumentMode', 'IW'))
    .filter(ee.Filter.eq('resolution_meters', 10))
    .filter(ee.Filter.eq('orbitProperties_pass', orbitPass))
    .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV'))
    .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VH'))
    .select(['VV', 'VH'])
    .map(function(img) { return img.toFloat(); });
}

function processS1Orbit(aoi, d, orbitPass) {
  var pre = getS1Orbit(aoi, d.s1PreStart, d.s1PreEnd, orbitPass);
  var evt = getS1Orbit(aoi, d.s1EventStart, d.s1EventEnd, orbitPass);
  var empty = ee.Image.constant([0, 0, 0, 0, 0])
    .rename(['post_VV', 'post_VH', 'diff_VV', 'diff_VH', 's1_urban_z'])
    .updateMask(ee.Image(0)).toFloat();

  var img = ee.Image(ee.Algorithms.If(pre.size().gt(0).and(evt.size().gt(0)), (function() {
    // Speckle-filter temporal composites once (~15x faster than per-scene filtering)
    var preMed = pre.median().focal_median(30, 'circle', 'meters').toFloat();
    var preStd = pre.reduce(ee.Reducer.stdDev()).select(['VV_stdDev', 'VH_stdDev']).toFloat();
    var evtMin = evt.min().focal_median(30, 'circle', 'meters').toFloat();
    var evtMed = evt.median().focal_median(30, 'circle', 'meters').toFloat();
    var diffVV = evtMin.select('VV').subtract(preMed.select('VV')).rename('diff_VV').toFloat();
    var diffVH = evtMin.select('VH').subtract(preMed.select('VH')).rename('diff_VH').toFloat();
    var urbanZ = evtMed.select('VV').subtract(preMed.select('VV')).abs()
      .divide(preStd.select('VV_stdDev').max(0.75))
      .max(evtMed.select('VH').subtract(preMed.select('VH')).abs()
        .divide(preStd.select('VH_stdDev').max(0.75)))
      .rename('s1_urban_z').toFloat();
    return ee.Image.cat([
      evtMin.select('VV').rename('post_VV'),
      evtMin.select('VH').rename('post_VH'),
      diffVV, diffVH, urbanZ
    ]).toFloat();
  })(), empty));

  return { preCount: pre.size(), evtCount: evt.size(), image: img };
}

function runStage3(sa, stage2Res) {
  var cfg = sa.config;
  var aoi = sa.aoi;
  var d = cfg.dates;

  // Physical domain masks
  var jrc = ee.Image(DATASETS.jrcGsw);
  var permWater = jrc.select('occurrence').unmask(0).gte(80)
    .or(jrc.select('seasonality').unmask(0).gte(10)).rename('jrc_perm_water').toByte();

  var demCol = ee.ImageCollection(DATASETS.dem).filterBounds(aoi.buffer(5000)).select('DEM');
  var slopeDeg = stage2Res
    ? stage2Res.slopeDeg
    : ee.Terrain.slope(demCol.mosaic().setDefaultProjection(demCol.first().projection())).toFloat();
  var hand = stage2Res
    ? stage2Res.hand
    : ee.Image(DATASETS.meritHydro).select('hnd').unmask(0).toFloat();
  var wc = stage2Res
    ? stage2Res.worldCover
    : ee.ImageCollection(DATASETS.worldCover).first().select('Map');

  var handMaxFlood = (cfg.id === 'LBY_DERNA_2023') ? 25.0 : 15.0;
  var handMaxScour = (cfg.id === 'LBY_DERNA_2023') ? 22.0 : 10.0;
  var validFloodDomain  = permWater.not().and(slopeDeg.lt(15.0)).and(hand.lte(handMaxFlood));
  var valleyScourDomain = permWater.not().and(slopeDeg.lt(22.0)).and(hand.lte(handMaxScour));
  var urbanLowHand      = wc.eq(50).and(permWater.not()).and(hand.lte(handMaxFlood));

  // --- 3A. Orbit-Separated Sentinel-1 SAR ---
  var asc = processS1Orbit(aoi, d, 'ASCENDING');
  var desc = processS1Orbit(aoi, d, 'DESCENDING');
  var s1Col = ee.ImageCollection([asc.image, desc.image]);
  var diffVH = s1Col.select('diff_VH').min().toFloat();
  var diffVV = s1Col.select('diff_VV').min().toFloat();
  var postVH = s1Col.select('post_VH').min().toFloat();
  var postVV = s1Col.select('post_VV').min().toFloat();
  var urbanZ = s1Col.select('s1_urban_z').max().toFloat();

  var sarFixed = diffVH.lte(-2.5).and(postVH.lte(-18.0))
    .or(diffVV.lte(-2.5).and(postVV.lte(-14.0))).and(validFloodDomain);
  var otsuVh = computeBoundedOtsu(diffVH.updateMask(validFloodDomain), 'diff_VH', aoi, 120, -5.5, -1.8, -2.5);
  var sarOtsu = diffVH.lte(otsuVh).and(postVH.lte(-17.0)).and(validFloodDomain);
  var sarRaw = sarFixed.or(sarOtsu).toByte();
  // Fast 3x3 morphological opening removes isolated 1-px noise (~10x faster than connectedPixelCount)
  var floodSarOnly = sarRaw.focal_min(1, 'square', 'pixels').focal_max(1, 'square', 'pixels')
    .unmask(0).clip(aoi).rename('flood_sar_only').toByte();

  var sarUrbanRaw = urbanZ.gte(2.5)
    .and(diffVV.abs().gte(2.0).or(diffVH.abs().gte(2.0)))
    .and(urbanLowHand).toByte();
  var impactSarUrban = sarUrbanRaw.focal_mode(1, 'square', 'pixels')
    .unmask(0).clip(aoi).rename('impact_sar_urban').toByte();

  // --- 3B. Sentinel-2 Optical Water + Rapid-Recession Scour/Mud ---
  var s2Pre = ee.ImageCollection(DATASETS.s2).filterBounds(aoi)
    .filterDate(d.s2PreStart, d.s2PreEnd)
    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 50)).map(maskAndIndexS2);
  var s2Post = ee.ImageCollection(DATASETS.s2).filterBounds(aoi)
    .filterDate(d.s2PostStart, d.s2PostEnd)
    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 60)).map(maskAndIndexS2);

  var pre = s2Pre.median().toFloat();
  var postMed = s2Post.median().toFloat();
  var postWet = s2Post.qualityMosaic('MNDWI').toFloat();

  var dMndwi = postWet.select('MNDWI').subtract(pre.select('MNDWI')).rename('dMNDWI').toFloat();
  var dNdvi  = postMed.select('NDVI').subtract(pre.select('NDVI')).rename('dNDVI').toFloat();
  var dBsi   = postMed.select('BSI').subtract(pre.select('BSI')).rename('dBSI').toFloat();
  var dNdti  = postMed.select('NDTI').subtract(pre.select('NDTI')).rename('dNDTI').toFloat();
  var specDiff = postMed.select(['B2', 'B3', 'B4', 'B8', 'B11', 'B12'])
    .subtract(pre.select(['B2', 'B3', 'B4', 'B8', 'B11', 'B12']))
    .pow(2).reduce(ee.Reducer.sum()).sqrt().rename('s2_spec_change').toFloat();

  var s2WaterRaw = dMndwi.gte(0.20).and(postWet.select('MNDWI').gte(-0.05))
    .and(validFloodDomain).toByte();
  var floodS2Water = s2WaterRaw.focal_min(1, 'square', 'pixels').focal_max(1, 'square', 'pixels')
    .unmask(0).clip(aoi).rename('flood_s2_water').toByte();

  var vegScour   = dNdvi.lte(-0.18).and(dBsi.gte(0.08));
  var mudDeposit = dNdti.gte(0.06).and(specDiff.gte(0.14));
  var urbanScour = urbanLowHand.and(specDiff.gte(0.16)).and(dBsi.gte(0.05).or(dMndwi.gte(0.10)));
  var s2ScourRaw = vegScour.or(mudDeposit).or(urbanScour)
    .and(valleyScourDomain).and(floodS2Water.not()).toByte();
  var impactS2ScourMud = s2ScourRaw.focal_min(1, 'square', 'pixels').focal_max(1, 'square', 'pixels')
    .unmask(0).clip(aoi).rename('impact_s2_scour_mud').toByte();

  // --- 3C. Multi-Sensor Hybrid Fusion & Attribution ---
  var waterUnion = floodSarOnly.or(floodS2Water).rename('flood_water_union').toByte();
  var hybridFootprint = waterUnion.or(impactS2ScourMud).or(impactSarUrban)
    .clip(aoi).rename('cascade_hybrid_footprint').toByte();

  // 1=SAR water only, 2=S2 water only, 3=SAR+S2 agreement, 4=Scour/mud/urban proxy
  var sourceCode = ee.Image(0).toByte()
    .where(impactS2ScourMud.or(impactSarUrban), 4)
    .where(floodSarOnly.and(floodS2Water.not()), 1)
    .where(floodS2Water.and(floodSarOnly.not()), 2)
    .where(floodSarOnly.and(floodS2Water), 3)
    .clip(aoi).rename('cascade_source_code').toByte();

  var pxKm2 = ee.Image.pixelArea().divide(1e6);
  var areaImg = ee.Image.cat([
    floodSarOnly.multiply(pxKm2).rename('area_sar_water_km2'),
    floodS2Water.multiply(pxKm2).rename('area_s2_water_km2'),
    waterUnion.multiply(pxKm2).rename('area_water_union_km2'),
    impactS2ScourMud.multiply(pxKm2).rename('area_s2_scour_km2'),
    impactSarUrban.multiply(pxKm2).rename('area_sar_urban_km2'),
    hybridFootprint.multiply(pxKm2).rename('area_hybrid_total_km2')
  ]);

  var areaSummary = areaImg.reduceRegion({
    reducer: ee.Reducer.sum(), geometry: aoi, scale: 20, maxPixels: 1e9, tileScale: 6
  });

  var basinImpact = areaImg.reduceRegions({
    collection: sa.basins, reducer: ee.Reducer.sum(), scale: 30, tileScale: 6
  }).map(function(f) {
    var bArea = f.geometry().area(100).divide(1e6);
    var hArea = ee.Number(ee.Algorithms.If(f.get('area_hybrid_total_km2'), f.get('area_hybrid_total_km2'), 0));
    return f.set({
      study_area: cfg.id,
      basin_area_km2: bArea,
      hybrid_impact_pct: hArea.divide(bArea.max(0.01)).multiply(100)
    });
  });

  var exportStack = ee.Image.cat([
    floodSarOnly, floodS2Water, waterUnion, impactS2ScourMud,
    impactSarUrban, hybridFootprint, sourceCode, permWater.clip(aoi)
  ]).clip(aoi).toByte();

  return {
    sceneCounts: {
      ascPre: asc.preCount, ascEvt: asc.evtCount,
      descPre: desc.preCount, descEvt: desc.evtCount,
      otsuVhDb: otsuVh, s2Pre: s2Pre.size(), s2Post: s2Post.size()
    },
    worldCover: wc.clip(aoi),
    postRgb: postMed.select(['B4', 'B3', 'B2']).clip(aoi),
    diffVH: diffVH.clip(aoi),
    dMndwi: dMndwi.clip(aoi),
    floodSarOnly: floodSarOnly,
    floodS2Water: floodS2Water,
    waterUnion: waterUnion,
    impactS2ScourMud: impactS2ScourMud,
    impactSarUrban: impactSarUrban,
    hybridFootprint: hybridFootprint,
    sourceCode: sourceCode,
    exportStack: exportStack,
    areaSummary: areaSummary,
    basinImpact: basinImpact
  };
}

// ============================================================================
// STAGE 4 — INDEPENDENT VALIDATION (STRATIFIED BY LAND COVER + DAMAGE HITS)
// ============================================================================

function buildConfusionFeature(countsDict, prefix, metaDict) {
  var tp = safeNum(countsDict, prefix + '__tp');
  var fp = safeNum(countsDict, prefix + '__fp');
  var fn = safeNum(countsDict, prefix + '__fn');
  var tn = safeNum(countsDict, prefix + '__tn');
  var tot = tp.add(fp).add(fn).add(tn).max(1e-6);

  var precision = tp.divide(tp.add(fp).max(1e-6));
  var recall    = tp.divide(tp.add(fn).max(1e-6));
  var far       = fp.divide(tp.add(fp).max(1e-6));
  var iou       = tp.divide(tp.add(fp).add(fn).max(1e-6));
  var f1        = tp.multiply(2).divide(tp.multiply(2).add(fp).add(fn).max(1e-6));
  var oa        = tp.add(tn).divide(tot);
  var pe        = tp.add(fp).multiply(tp.add(fn)).add(fn.add(tn).multiply(fp.add(tn)))
    .divide(tot.pow(2));
  var kappa     = oa.subtract(pe).divide(ee.Number(1).subtract(pe).max(1e-6));

  return ee.Feature(null, ee.Dictionary(metaDict).combine({
    tp_ha: tp, fp_ha: fp, fn_ha: fn, tn_ha: tn,
    ref_area_ha: tp.add(fn), pred_area_ha: tp.add(fp),
    iou_csi: iou, f1_score: f1, precision: precision,
    recall_pod: recall, false_alarm_ratio: far,
    overall_accuracy: oa, cohens_kappa: kappa
  }));
}

function runStage4Validation(sa, stage3Res) {
  var id = sa.config.id;
  var assets = VALIDATION_ASSETS[id];
  var emsAoi = ee.FeatureCollection(assets.copernicusEmsAoi).geometry();
  var emsFloodFc = ee.FeatureCollection(assets.copernicusEmsFlood);
  var emsDamageFc = ee.FeatureCollection(assets.copernicusEmsDamage);

  var emsRef = ee.Image(0).byte().paint(emsFloodFc, 1).clip(emsAoi);
  var wc = stage3Res.worldCover;
  var pxHa = ee.Image.pixelArea().divide(1e4);

  var strata = [
    { name: 'ALL',           mask: ee.Image(1).clip(emsAoi) },
    { name: 'URBAN',         mask: wc.eq(50).clip(emsAoi) },
    { name: 'CROPLAND',      mask: wc.eq(40).clip(emsAoi) },
    { name: 'BARE_WADI_VEG', mask: wc.eq(10).or(wc.eq(20)).or(wc.eq(30)).or(wc.eq(60)).clip(emsAoi) }
  ];

  var models = [
    { name: 'S1_SAR_ONLY',       img: stage3Res.floodSarOnly },
    { name: 'S2_WATER_ONLY',     img: stage3Res.floodS2Water },
    { name: 'S1_S2_WATER_UNION', img: stage3Res.waterUnion },
    { name: 'HYBRID_CASCADE',    img: stage3Res.hybridFootprint }
  ];

  // Collapse all (benchmark x model x stratum) confusion-matrix bands into ONE
  // single reduceRegion() call to eliminate "Too many concurrent aggregations" errors.
  var bandImgs = [];
  var specs = [];

  function addEvalSpec(benchName, refImg, modelObj, stratumObj) {
    var prefix = benchName + '__' + modelObj.name + '__' + stratumObj.name;
    var p = modelObj.img.unmask(0).gt(0).updateMask(stratumObj.mask);
    var r = refImg.unmask(0).gt(0).updateMask(stratumObj.mask);
    bandImgs.push(
      p.and(r).multiply(pxHa).rename(prefix + '__tp').toFloat(),
      p.and(r.not()).multiply(pxHa).rename(prefix + '__fp').toFloat(),
      p.not().and(r).multiply(pxHa).rename(prefix + '__fn').toFloat(),
      p.not().and(r.not()).multiply(pxHa).rename(prefix + '__tn').toFloat()
    );
    specs.push({
      prefix: prefix,
      meta: { study_area: id, benchmark: benchName, model: modelObj.name, stratum: stratumObj.name }
    });
  }

  models.forEach(function(m) {
    strata.forEach(function(st) {
      addEvalSpec('COPERNICUS_EMS', emsRef, m, st);
    });
  });

  // Additional independent UNOSAT Pléiades validation for Derna
  if (id === 'LBY_DERNA_2023') {
    var unosatFc = ee.FeatureCollection(assets.unosatPhrFlood);
    var unosatRef = ee.Image(0).byte().paint(unosatFc, 1).clip(emsAoi);
    models.forEach(function(m) {
      addEvalSpec('UNOSAT_PHR_20230913', unosatRef, m, strata[0]);
    });
  }

  var allCounts = ee.Image.cat(bandImgs).reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: emsAoi,
    scale: 20,
    maxPixels: 1e9,
    tileScale: 8
  });

  var rows = specs.map(function(sp) {
    return buildConfusionFeature(allCounts, sp.prefix, sp.meta);
  });

  // Operational Damaged/Affected Building Hit Rate (exact pixel + 30 m buffer)
  var dmgPts = emsDamageFc.map(function(f) { return ee.Feature(f.geometry().centroid(5)); });
  var hitStack = ee.Image.cat([
    stage3Res.floodSarOnly.rename('hit_sar'),
    stage3Res.hybridFootprint.rename('hit_hybrid'),
    stage3Res.hybridFootprint.focal_max(30, 'circle', 'meters').rename('hit_hybrid_30m')
  ]).toFloat();
  var dmgSampled = hitStack.reduceRegions({
    collection: dmgPts, reducer: ee.Reducer.first(), scale: 20, tileScale: 8
  });
  var nDmg = dmgSampled.size().max(1);
  var damageHitRate = ee.FeatureCollection([ee.Feature(null, {
    study_area: id,
    benchmark: 'COPERNICUS_EMS_DAMAGE',
    n_damaged_assets: dmgSampled.size(),
    sar_hit_rate: dmgSampled.filter(ee.Filter.gt('hit_sar', 0)).size().divide(nDmg),
    hybrid_hit_rate: dmgSampled.filter(ee.Filter.gt('hit_hybrid', 0)).size().divide(nDmg),
    hybrid_30m_hit_rate: dmgSampled.filter(ee.Filter.gt('hit_hybrid_30m', 0)).size().divide(nDmg)
  })]);

  return {
    emsAoi: emsAoi,
    emsFloodFc: emsFloodFc,
    emsDamageFc: emsDamageFc,
    validationTable: ee.FeatureCollection(rows),
    damageHitRate: damageHitRate
  };
}

// ============================================================================
// STAGE 5 — HYDROBASINS HOTSPOT ZONING (PCUFZ) & HUMAN/ASSET EXPOSURE
// ============================================================================

function runStage5Exposure(sa, stage2Res, stage3Res) {
  var cfg = sa.config;
  var aoi = sa.aoi;
  var crfci = stage2Res.crfciCoupled;
  var hybrid = stage3Res.hybridFootprint;
  var sarOnly = stage3Res.floodSarOnly;
  var wc = stage3Res.worldCover;

  // Potential Cascading Urban Flood Hazard Zone (PCUFZ, 1-4; non-causal framing):
  //   1 = Low Potential Hazard
  //   2 = Moderate Potential Hazard (high susceptibility OR isolated low-susc impact)
  //   3 = High Potential Hazard (moderate/high susceptibility + detected impact)
  //   4 = Very High Potential Cascading Hotspot (very-high susceptibility + detected impact)
  var pcufz = ee.Image(1).toByte()
    .where(crfci.gte(0.55).and(hybrid.eq(0)), 2)
    .where(crfci.lt(0.35).and(hybrid.eq(1)), 2)
    .where(crfci.gte(0.35).and(crfci.lt(0.65)).and(hybrid.eq(1)), 3)
    .where(crfci.gte(0.65).and(hybrid.eq(1)), 4)
    .clip(aoi).rename('pcufz_class');

  // WorldPop 100 m population (2020 latest global release)
  var worldPop = ee.ImageCollection(DATASETS.worldPop)
    .filter(ee.Filter.eq('country', cfg.countryIso3))
    .filter(ee.Filter.eq('year', 2020))
    .select('population').mosaic().unmask(0).clip(aoi).rename('pop').toFloat();

  var pxHa = ee.Image.pixelArea().divide(1e4);
  var expImg = ee.Image.cat([
    worldPop.rename('pop_total'),
    worldPop.multiply(hybrid).rename('pop_exposed_hybrid'),
    worldPop.multiply(sarOnly).rename('pop_exposed_sar'),
    worldPop.multiply(pcufz.gte(3)).rename('pop_pcufz_high_vhigh'),
    worldPop.multiply(pcufz.eq(4)).rename('pop_pcufz_vhigh'),
    hybrid.multiply(pxHa).rename('impact_total_ha'),
    hybrid.and(wc.eq(50)).multiply(pxHa).rename('impact_urban_ha'),
    hybrid.and(wc.eq(40)).multiply(pxHa).rename('impact_cropland_ha'),
    hybrid.and(wc.eq(60)).multiply(pxHa).rename('impact_bare_wadi_ha'),
    pcufz.gte(3).multiply(pxHa).rename('pcufz_high_vhigh_ha'),
    pcufz.eq(4).multiply(pxHa).rename('pcufz_vhigh_ha')
  ]).toFloat();

  var basinExposure = expImg.reduceRegions({
    collection: sa.basins, reducer: ee.Reducer.sum(), scale: 100, tileScale: 8
  }).map(function(f) {
    return f.set({
      study_area: cfg.id,
      basin_area_km2: f.geometry().area(100).divide(1e6)
    });
  });

  var totalExposure = expImg.reduceRegion({
    reducer: ee.Reducer.sum(), geometry: aoi, scale: 100, maxPixels: 1e9, tileScale: 8
  });

  // Google Open Buildings v3 (confidence >= 0.75) — spatially indexed per sub-basin
  // (avoids loading the entire AOI's buildings into memory at once)
  var buildingSummary = null;
  if (INCLUDE_OPEN_BUILDINGS) {
    var bldgCol = ee.FeatureCollection(DATASETS.openBuildings)
      .filter(ee.Filter.gte('confidence', 0.75));
    var sampleStack = ee.Image.cat([hybrid, sarOnly, pcufz]);

    buildingSummary = sa.basins.map(function(b) {
      var bGeom = b.geometry();
      var pts = bldgCol.filterBounds(bGeom).map(function(f) {
        return ee.Feature(f.geometry().centroid(5), {
          area_m2: f.get('area_in_meters')
        });
      });
      var sampled = sampleStack.reduceRegions({
        collection: pts, reducer: ee.Reducer.first(), scale: 20, tileScale: 8
      });
      var expH = sampled.filter(ee.Filter.eq('cascade_hybrid_footprint', 1));
      var expS = sampled.filter(ee.Filter.eq('flood_sar_only', 1));
      var expV = sampled.filter(ee.Filter.eq('pcufz_class', 4));
      return ee.Feature(null, {
        study_area: cfg.id,
        HYBAS_ID: b.get('HYBAS_ID'),
        bldgs_total: sampled.size(),
        bldgs_exposed_hybrid: expH.size(),
        bldgs_exposed_hybrid_m2: expH.aggregate_sum('area_m2'),
        bldgs_exposed_sar: expS.size(),
        bldgs_pcufz_vhigh: expV.size()
      });
    });
  }

  return {
    pcufz: pcufz,
    worldPop: worldPop,
    basinExposure: basinExposure,
    totalExposure: totalExposure,
    buildingSummary: buildingSummary
  };
}

// ============================================================================
// STAGE 6 — MEMORY-SAFE GOOGLE DRIVE EXPORTS (CSVs + CARTOGRAPHIC GeoTIFFs)
// ============================================================================

function queueExports(sa, s1, s2, s3, s4, s5) {
  var id = sa.config.id;
  var region = sa.aoi.bounds();

  if (s1) {
    Export.table.toDrive({ collection: s1.chirpsDaily,       description: id + '_S1_chirps_daily',         folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    Export.table.toDrive({ collection: s1.imergDaily,        description: id + '_S1_imerg_daily',          folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    Export.table.toDrive({ collection: s1.basinRainfall,     description: id + '_S1_basin_rainfall',       folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    Export.table.toDrive({ collection: s1.reservoirMonthly,  description: id + '_S1_reservoir_monthly',    folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    Export.table.toDrive({ collection: s1.reservoirBiweekly, description: id + '_S1_reservoir_biweekly',   folder: DRIVE_FOLDER, fileFormat: 'CSV' });
  }
  if (s2) {
    Export.table.toDrive({ collection: s2.basinSummary,      description: id + '_S2_basin_susceptibility', folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    Export.image.toDrive({
      image: s2.stack.select(['crfci_static', 'crfci_coupled', 'crfci_class', 'hand_m', 'slope_deg', 'spi', 'f_dam_corridor']).toFloat(),
      description: id + '_S2_CRFCI_30m', folder: DRIVE_FOLDER, region: region, scale: 30, crs: 'EPSG:4326', maxPixels: 1e9
    });
  }
  if (s3) {
    Export.table.toDrive({ collection: s3.basinImpact,       description: id + '_S3_basin_multisensor',    folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    Export.image.toDrive({
      image: s3.exportStack.toByte(),
      description: id + '_S3_multisensor_30m', folder: DRIVE_FOLDER, region: region, scale: 30, crs: 'EPSG:4326', maxPixels: 1e9
    });
    Export.image.toDrive({
      image: s3.postRgb.visualize({ min: 0.02, max: 0.30 }),
      description: id + '_S6_post_S2_RGB_30m', folder: DRIVE_FOLDER, region: region, scale: 30, crs: 'EPSG:4326', maxPixels: 1e9
    });
  }
  if (s4) {
    Export.table.toDrive({ collection: s4.validationTable,   description: id + '_S4_validation_metrics',   folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    Export.table.toDrive({ collection: s4.damageHitRate,     description: id + '_S4_damage_hit_rate',      folder: DRIVE_FOLDER, fileFormat: 'CSV' });
  }
  if (s5) {
    Export.table.toDrive({ collection: s5.basinExposure,     description: id + '_S5_basin_exposure',       folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    if (s5.buildingSummary) {
      Export.table.toDrive({ collection: s5.buildingSummary, description: id + '_S5_open_buildings_exp',   folder: DRIVE_FOLDER, fileFormat: 'CSV' });
    }
    Export.image.toDrive({
      image: s5.pcufz.toByte(),
      description: id + '_S5_PCUFZ_30m', folder: DRIVE_FOLDER, region: region, scale: 30, crs: 'EPSG:4326', maxPixels: 1e9
    });
  }
}

// ============================================================================
// MAIN EXECUTION RUNNER
// ============================================================================

if (typeof Map !== 'undefined' && typeof print !== 'undefined') {
  var targets = (RUN_TARGET === 'ALL') ? Object.keys(STUDY_AREAS) : [RUN_TARGET];

  targets.forEach(function(key) {
    var sa = getStudyAreaBasins(key);
    var s1 = RUN_STAGE_1_RAINFALL_RESERVOIR ? runStage1(sa) : null;
    var s2 = RUN_STAGE_2_SUSCEPTIBILITY     ? runStage2(sa, s1) : null;
    var s3 = RUN_STAGE_3_FLOOD_DETECTION    ? runStage3(sa, s2) : null;
    var s4 = (RUN_STAGE_4_VALIDATION && s3) ? runStage4Validation(sa, s3) : null;
    var s5 = (RUN_STAGE_5_HOTSPOTS_EXPOSURE && s2 && s3) ? runStage5Exposure(sa, s2, s3) : null;

    if (RENDER_MAP_AND_PRINT) {
      print('============================================================');
      print('STUDY AREA: ' + key + ' — ' + sa.config.eventTitle);
      print('HydroBASINS L12 count:', sa.basins.size());
      print('AOI area (km2):', sa.aoi.area(100).divide(1e6));
      print('HYBAS_IDs:', sa.basins.aggregate_array('HYBAS_ID'));

      if (s1) {
        print(key + ' [Stage 1] Rainfall Headline Stats:', s1.headlineStats);
        Map.addLayer(s1.rainfallImage.select('chirps_zscore'),
          { min: -1, max: 5, palette: ['2b83ba', 'ffffbf', 'fdae61', 'd7191c', '67001f'] },
          key + ' S1 CHIRPS Anomaly (z)', false);
        Map.addLayer(s1.preBreachMndwi,
          { min: -0.5, max: 0.6, palette: ['8c510a', 'f6e8c3', '80cdc1', '01665e'] },
          key + ' S1 Pre-Breach Reservoir MNDWI', false);
      }

      if (s2) {
        Map.addLayer(s2.crfciCoupled,
          { min: 0.15, max: 0.85, palette: ['2c7bb6', 'abd9e9', 'ffffbf', 'fdae61', 'd7191c'] },
          key + ' S2 CRFCI Susceptibility (0-1)', false);
      }

      if (s3) {
        print(key + ' [Stage 3] Scene Counts & Otsu:', s3.sceneCounts);
        print(key + ' [Stage 3] Multi-Sensor Area Summary (km2):', s3.areaSummary);
        Map.addLayer(s3.postRgb, { min: 0.02, max: 0.30 }, key + ' S3 Post-Event S2 RGB', false);
        Map.addLayer(s3.sourceCode.selfMask(),
          { min: 1, max: 4, palette: ['1f78b4', '00bcd4', '08306b', 'e31a1c'] },
          key + ' S3 Cascade Source (1=SAR, 2=S2, 3=Both, 4=Scour/Urban)', true);
      }

      if (s4) {
        print(key + ' [Stage 4] Stratified Validation Metrics:', s4.validationTable);
        print(key + ' [Stage 4] Damaged Building Hit Rate:', s4.damageHitRate);
        Map.addLayer(s4.emsFloodFc.style({ color: 'ff00ff', fillColor: 'ff00ff33', width: 1.5 }),
          {}, key + ' S4 Copernicus EMS Reference', false);
      }

      if (s5) {
        print(key + ' [Stage 5] Total Population & Land-Cover Exposure:', s5.totalExposure);
        Map.addLayer(s5.pcufz,
          { min: 1, max: 4, palette: ['2c7bb6', 'abd9e9', 'fdae61', 'd7191c'] },
          key + ' S5 PCUFZ 4-Class Hazard Zones', false);
      }

      Map.addLayer(sa.basins.style({ color: '222222', fillColor: '00000000', width: 1.2 }),
        {}, key + ' HydroBASINS L12', true);
      Map.addLayer(sa.dams, { color: 'ffff00' }, key + ' Verified Dam(s)', true);
    }

    if (ENABLE_EXPORTS) {
      queueExports(sa, s1, s2, s3, s4, s5);
    }
  });

  if (RENDER_MAP_AND_PRINT) {
    Map.centerObject(getStudyAreaBasins(targets[0]).aoi, 10);
  }
}
