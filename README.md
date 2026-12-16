# 3D-LAKES Example Code Repository

This repository contains example code for 3D-Global Lakes (3D-LAKES) dataset. The datest includes the area-elevation (A-E) relationship and three-dimensional bathymetry for 510,530 global lakes and reservoirs, representing 98.9% of global surface water storage capacity. Level 1 (L1) and Level 2 (L2) A-E relationships are included. L1 products were created using ICESat-2 and Landsat satellites, while L2 products, derived from interpolation and extrapolation, may contain errors.

*The elevation values represent heights above the WGS84 ellipsoid in the ITRF2014 reference frame.

Examples in this repository:

1. Generation of Quality Controlled A-E Relationships.ipynb
This notebook demonstrates how to generate Level 1 (L1) and Level 2 (L2) A-E relationships from preliminary A-E data points.

2. Global Bathymetry Download.js
This script provides Java code to generate and download a 3D bathymetry map using Google Earth Engine. To use it, copy and paste the code into the Google Earth Engine editor, and then execute.
   
### Custom polygon example

[TWDB polygon Colab notebook](TWDB_polygon_3D_LAKES_Colab.ipynb) identifies overlapping HydroLAKES polygons and creates a clipped bathymetry map and an approximate custom-polygon area–elevation curve. The default example loads a Lake Conroe polygon from the public H-GAC reservoir layer (credited to TWDB), so no file upload is needed; users may alternatively upload a single WGS84 GeoJSON polygon. An Earth Engine-enabled project and access to the 3D-LAKES Earth Engine asset are required.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ChiHsiang-67/3D-LAKES/blob/main/TWDB_polygon_3D_LAKES_Colab.ipynb)

### Vertical datum conversion example

[Lake Conroe vertical datum Colab notebook](3D_LAKES_VDatum_Colab.ipynb) demonstrates converting original Level 1 ITRF2014 ellipsoidal heights to NAVD88 using NOAA VDatum and GEOID18. It uses one representative outlet location and assumed coordinate epochs for illustration; verify both for scientific use. This example does not transform polygon geometry or recompute areas.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ChiHsiang-67/3D-LAKES/blob/main/3D_LAKES_VDatum_Colab.ipynb)

For a quick visual and three-dimensional bathymetry, please visit this link.
https://planet-test-projectchi.projects.earthengine.app/view/d-lakes

For downloading all the A-E curve bathymetry, please visit this link.:
https://doi.org/10.5281/zenodo.12725774

For detailed methodology and validation, see Huang (2025)*.

* Huang, C.H., Zhang, S., Shah, D. et al. 3D-LAKES: Three-Dimensional Global Lake and Reservoir Bathymetry from ICESat-2 Altimetry and Landsat Imagery. Sci Data 12, 1625 (2025). https://doi.org/10.1038/s41597-025-05911-y
