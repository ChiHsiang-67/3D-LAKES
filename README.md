# 3D-LAKES Example Code Repository

This repository contains example code for 3D-Global Lakes (3D-LAKES) dataset. The datest includes the area-elevation (A-E) relationship and three-dimensional bathymetry for 510,530 global lakes and reservoirs, representing 98.9% of global surface water storage capacity. Level 1 (L1) and Level 2 (L2) A-E relationships are included. L1 products were created using ICESat-2 and Landsat satellites, while L2 products, derived from interpolation and extrapolation, may contain errors.

*The elevation values represent heights above the WGS84 ellipsoid in the ITRF2014 reference frame.

Two examples are included in this repository:

1. Generation of Quality Controlled A-E Relationships.ipynb
This notebook demonstrates how to generate Level 1 (L1) and Level 2 (L2) A-E relationships from preliminary A-E data points.

2. Global Bathymetry Download.js
This script provides Java code to generate and download a 3D bathymetry map using Google Earth Engine. To use it, copy and paste the code into the Google Earth Engine editor, and then execute.
   
For a quick visual and three-dimensional bathymetry, please visit this link.
https://planet-test-projectchi.projects.earthengine.app/view/d-lakes

For downloading all the A-E curve bathymetry, please visit this link.:
https://doi.org/10.5281/zenodo.12725774

For detailed methodology and validation, see Huang (2025)*.

* Huang, C.H., Zhang, S., Shah, D. et al. 3D-LAKES: Three-Dimensional Global Lake and Reservoir Bathymetry from ICESat-2 Altimetry and Landsat Imagery. Sci Data 12, 1625 (2025). https://doi.org/10.1038/s41597-025-05911-y
