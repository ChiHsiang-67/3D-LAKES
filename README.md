# 3D-LAKES Example Code Repository

This repository contains example code for 3D-Global Lakes (3D-LAKES) dataset. The datest includes the area-elevation (A-E) relationship and three-dimensional bathymetry for 510,530 global lakes and reservoirs, representing 98.9% of global surface water storage capacity. Level 1 (L1) and Level 2 (L2) A-E relationships are included. L1 products were created using ICESat-2 and Landsat satellites, while L2 products, derived from interpolation and extrapolation, may contain errors.

***The elevation values represent heights above the WGS84 ellipsoid in the ITRF2014 reference frame.**

For a quick visual and three-dimensional bathymetry, please visit this link.
https://planet-test-projectchi.projects.earthengine.app/view/d-lakes

For downloading all the A-E curve bathymetry, please visit this link:
[https://doi.org/10.5281/zenodo.15869612](https://zenodo.org/records/15869612)

## Examples in this repository

1. [Generate quality-controlled A–E relationships](Generation%20of%20Quality%20Controlled%20A-E%20Relationships.ipynb) — Methodology for Level 1 (L1) and Level 2 (L2) A–E relationships from preliminary data points.

2. [Download global bathymetry](Global%20Bathymetry%20Download.js) — Generate and export a bathymetry map.

3. [Read and search the ST table](3D-LAKES_ST_Colab_Example.ipynb) — Load the lookup table to find lakes by PLD (using by SWOT) and HydroLAKES ID.

4. [Analyze a custom polygon](Costimize_polygon_3D_LAKES_Colab.ipynb) — Custom-polygon A–E curves. Lake Conroe is included as an example.

5. [Convert vertical datums](3D_LAKES_VDatum_Colab.ipynb) — Use NOAA VDatum to demonstrate converting Lake Conroe's ellipsoidal elevations to NAVD88. The included location and epochs are illustrative and should be verified for scientific use.

### Custom polygon example

[TWDB polygon Colab notebook](Costimize_polygon_3D_LAKES_Colab.ipynb) identifies overlapping HydroLAKES polygons and creates a clipped bathymetry map and an approximate custom-polygon area–elevation curve. The default example automatically reads a [Lake Conroe shapefile](examples/lake_conroe_shapefile.zip) stored in this repository, sourced from the H-GAC reservoir layer (credited to TWDB), so no file upload or live H-GAC request is needed; users may alternatively upload a single WGS84 GeoJSON polygon. An Earth Engine-enabled project and access to the 3D-LAKES Earth Engine asset are required.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ChiHsiang-67/3D-LAKES/blob/main/Costimize_polygon_3D_LAKES_Colab.ipynb)


### Vertical datum conversion example

[Lake Conroe vertical datum Colab notebook](3D_LAKES_VDatum_Colab.ipynb) demonstrates converting original Level 1 ITRF2014 ellipsoidal heights to NAVD88 using NOAA VDatum and GEOID18. It uses one representative outlet location and assumed coordinate epochs for illustration; verify both for scientific use. This example does not transform polygon geometry or recompute areas.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ChiHsiang-67/3D-LAKES/blob/main/3D_LAKES_VDatum_Colab.ipynb)

For detailed methodology and validation, see Huang (2025)*.

* Huang, C.H., Zhang, S., Shah, D. et al. 3D-LAKES: Three-Dimensional Global Lake and Reservoir Bathymetry from ICESat-2 Altimetry and Landsat Imagery. Sci Data 12, 1625 (2025). https://doi.org/10.1038/s41597-025-05911-y
