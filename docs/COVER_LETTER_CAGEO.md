# Cover Letter — *Computers & Geosciences*

**Date:** December 22, 2026

**To:**  
The Editors-in-Chief  
*Computers & Geosciences* (Elsevier)

**Subject:** Submission of Original Research Manuscript — *"A Cloud-Native Multi-Sensor Computing Framework for Extreme-Rainfall and Dam-Failure Cascading Urban Flood Hazards in Semi-Arid Africa"*

Dear Editors-in-Chief,

Please consider our original research manuscript, **"A Cloud-Native Multi-Sensor Computing Framework for Extreme-Rainfall and Dam-Failure Cascading Urban Flood Hazards in Semi-Arid Africa,"** for publication as a Research Paper in *Computers & Geosciences* (Subscription publishing route).

### Scientific and Computational Fit with *Computers & Geosciences*
This work sits directly at the intersection of geospatial cloud computing, multi-sensor algorithmic fusion, and reproducible geoscientific software engineering. We develop and benchmark a self-contained, single-file, six-stage Google Earth Engine (GEE) JavaScript pipeline (`1,128` lines) coupled with a zero-dependency Python 3 auditing, BigTIFF decoding, and cartographic rendering suite (`2,964` lines) across two landmark semi-arid African dam-failure cascades: **Maiduguri, Nigeria (Alau Dam breach, September 2024)** and **Derna, Libya (Storm Daniel twin-dam collapse, September 2023)**.

Specifically, our manuscript delivers four computational and methodological contributions aligned with the journal's scope:
1. **Cloud-Native Algorithmic Optimization:** We solve two recurrent GEE distributed-execution bottlenecks: replacing 50 km tiled `cumulativeCost` routing (which stalled >2 hours during 30 m exports) with an **O(1) pixelwise valley-confined dam-corridor proximity formulation** (>100× speedup), and collapsing 16–20 stratified validation `reduceRegion()` calls into a **single-pass multi-band reduction** to eliminate concurrent-aggregation ceilings.
2. **Multi-Sensor Fusion & Failure-Mode Benchmarking:** Validating strictly against programmatically audited Copernicus EMS (`EMSR753`, `EMSR696`) and UNOSAT Pléiades (`FL20230912LBY`) vector footprints, we show that standard Sentinel-1 SAR open-water mapping collapses inside dense African urban fabric (Maiduguri urban F1 = 0.033; 0.6% damaged-building hit rate), underestimating exposed population by 6.6× and exposed Google Open Buildings v3 structures by 38.9×. Fusing orbit-separated SAR urban-disruption with Sentinel-2 water, turbidity, and scour indices raises Maiduguri overall accuracy to F1 = 0.726 (urban F1 18× to 0.585; damaged-building hit rate 55× to 33.0% exact / 46.1% within 30 m) and improves rapid-recession Derna IoU by +42% (EMS) and +61% (UNOSAT Pléiades).
3. **Rainfall Product & Open-Data Coverage Diagnostics:** We document an ~83× CHIRPS Daily underestimation of Storm Daniel in Cyrenaica relative to sub-daily GPM IMERG v07 (1.4 mm vs. 116.0 mm mean; 173.8 mm/day peak) and explicitly audit the exclusion of Libya from Google Open Buildings v3.
4. **Open, MIT-Licensed, Reproducible Software:** In full compliance with *Computers & Geosciences*' Computer Code Availability guidelines, all source code, validation audit scripts, exported CSV benchmarks, and reproducible figure/map scripts are publicly archived under the MIT License on GitHub at **https://github.com/abdullyahuza/africa-dam-flood-cascades-gee**.

### Declarations
- This manuscript is original, has not been published previously, and is not under consideration for publication elsewhere.
- All software and source code are openly accessible on GitHub under the MIT License.
- There are no conflicts of interest to declare.

Thank you for your time and consideration. I look forward to your editorial assessment.

Sincerely,

**Abdulrazak Yahuza**  
Department of Computer Science  
Kaduna Polytechnic, Kaduna, Nigeria  
E-mail: `yahuzaabdulrazak@gmail.com`  
GitHub: https://github.com/abdullyahuza/africa-dam-flood-cascades-gee
