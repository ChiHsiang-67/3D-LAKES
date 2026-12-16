# %% [markdown]
# # Custom TWDB polygon: find HydroLAKES ID and make an A–E curve
# In Colab, run the cells in order. The default loads a public Lake Conroe
# polygon; optionally upload your own WGS84 GeoJSON. Review candidate matches.
# The polygon-specific curve is calculated
# from mapped raster pixels, not the official whole-lake curve or a TWDB survey.

# %%
import ast
import json
import math
import urllib.parse
import urllib.request
import ee
import geemap
import matplotlib.pyplot as plt
import pandas as pd
from google.colab import files

EE_PROJECT = "YOUR_EARTH_ENGINE_PROJECT_ID"
if EE_PROJECT == "YOUR_EARTH_ENGINE_PROJECT_ID":
    raise ValueError("Set EE_PROJECT to your Earth Engine-enabled project ID.")
ee.Authenticate()
ee.Initialize(project=EE_PROJECT)

# %% [markdown]
# ## 1. Choose a reservoir polygon
# By default, load Lake Conroe from the Houston-Galveston Area Council (H-GAC)
# public major reservoirs layer, which credits the Texas Water Development
# Board (TWDB): https://gis.h-gac.com/arcgis/rest/services/Open_Data/Environment/MapServer/2
# Change INPUT_MODE to "upload" to use your own single-feature WGS84 GeoJSON.
# Convert shapefiles to GeoJSON first. The public service must be reachable.

# %%
INPUT_MODE = "example"  # "example" (Lake Conroe) or "upload" (your GeoJSON)
if INPUT_MODE == "example":
    url = "https://gis.h-gac.com/arcgis/rest/services/Open_Data/Environment/MapServer/2/query"
    params = {"where": "OBJECTID=7", "outFields": "OBJECTID,RES_NAME",
              "returnGeometry": "true", "outSR": "4326",
              "returnZ": "false", "returnM": "false", "f": "geojson"}
    try:
        with urllib.request.urlopen(url + "?" + urllib.parse.urlencode(params), timeout=60) as response:
            data = json.load(response)
    except Exception as exc:
        raise RuntimeError("Could not load the public H-GAC example; retry or use upload mode.") from exc
    if data.get("error"):
        raise ValueError(f"The H-GAC service returned an error: {data['error']}")
    file_name = "Lake Conroe (H-GAC/TWDB example)"
    example_features = data.get("features", [])
    if len(example_features) != 1 or example_features[0].get("properties", {}).get("RES_NAME") != "LAKE CONROE":
        raise ValueError("The H-GAC result is not the expected single Lake Conroe polygon.")
elif INPUT_MODE == "upload":
    uploaded = files.upload()
    if len(uploaded) != 1:
        raise ValueError("Upload exactly one GeoJSON file.")
    file_name, file_bytes = next(iter(uploaded.items()))
    data = json.loads(file_bytes.decode("utf-8-sig"))
else:
    raise ValueError("Set INPUT_MODE to 'example' or 'upload'.")
if data.get("type") == "FeatureCollection":
    features = data.get("features", [])
    if len(features) != 1:
        raise ValueError("The GeoJSON must contain exactly one reservoir feature.")
    geometry = features[0].get("geometry")
elif data.get("type") == "Feature":
    geometry = data.get("geometry")
else:
    geometry = data
if not geometry or geometry.get("type") not in ("Polygon", "MultiPolygon"):
    raise ValueError("The input must contain a Polygon or MultiPolygon.")
# GIS services may include Z and measure values, including nulls. Earth Engine
# needs two-dimensional longitude/latitude coordinates for this example.
def coordinates_2d(coordinates):
    if coordinates and isinstance(coordinates[0], (int, float)):
        if len(coordinates) < 2 or not isinstance(coordinates[1], (int, float)):
            raise ValueError("Invalid GeoJSON coordinate.")
        return coordinates[:2]
    return [coordinates_2d(part) for part in coordinates]
geometry = {"type": geometry["type"], "coordinates": coordinates_2d(geometry["coordinates"])}
custom_polygon = ee.Geometry(geometry)
custom_area_m2 = custom_polygon.area(maxError=10).getInfo()
if custom_area_m2 <= 0:
    raise ValueError("The input polygon has zero area.")
print(f"Input: {file_name}; polygon area: {custom_area_m2 / 1e6:.3f} km²")

# %% [markdown]
# ## 2. Find possible HydroLAKES matches
# Rank by intersection area and compare overlap percentages relative to each
# polygon. Different survey dates or nearby lakes can make the match ambiguous.

# %%
hydrolakes = ee.FeatureCollection(
    "projects/sat-io/open-datasets/HydroLakes/lake_poly_v10"
)
def score_overlap(feature):
    feature = ee.Feature(feature)
    lake_geom = feature.geometry()
    overlap = lake_geom.intersection(custom_polygon, ee.ErrorMargin(10)).area(10)
    return feature.set({
        "overlap_m2": overlap,
        "custom_overlap_pct": overlap.divide(custom_area_m2).multiply(100),
        "hydrolake_overlap_pct": overlap.divide(lake_geom.area(10)).multiply(100),
    })

candidates = (hydrolakes.filterBounds(custom_polygon).map(score_overlap)
              .filter(ee.Filter.gt("overlap_m2", 0))
              .sort("overlap_m2", False))
candidate_count = candidates.size().getInfo()
if candidate_count == 0:
    raise ValueError("No HydroLAKES polygons overlap the input. Check CRS and geometry.")
top = candidates.limit(10).select(
    ["Hylak_id", "Lake_name", "overlap_m2",
     "custom_overlap_pct", "hydrolake_overlap_pct"], retainGeometry=False
).getInfo()["features"]
rows = []
for candidate in top:
    props = candidate["properties"]
    rows.append({key: props.get(key) for key in
                 ("Hylak_id", "Lake_name", "overlap_m2",
                  "custom_overlap_pct", "hydrolake_overlap_pct")})
display(pd.DataFrame(rows))
print(f"{candidate_count} overlapping candidate(s); showing up to 10.")
match_map = geemap.Map()
match_map.add_basemap("SATELLITE")
match_map.add_layer(candidates.style(**{
    "color": "00FFFF", "fillColor": "00000000", "width": 2
}), {}, "HydroLAKES candidates")
match_map.add_layer(ee.FeatureCollection([ee.Feature(custom_polygon)]).style(**{
    "color": "FFFF00", "fillColor": "00000000", "width": 2
}), {}, "Custom TWDB polygon")
match_map.center_object(custom_polygon, 11)
display(match_map)

# %% [markdown]
# ## 3. Confirm the HydroLAKES ID and load the 3D-LAKES mapping
# Lake Conroe's default ID is 9526. Inspect all overlaps: one TWDB polygon may
# intersect several HydroLAKES polygons. The selected lake's mapping is applied
# throughout the custom polygon, including any other lakes it contains. Review
# this assumption carefully. For upload mode, enter a reviewed numeric ID from
# the candidates. The asset's index field is
# the HydroLAKES ID in the original GEE script, not a Python row number. The
# asset must be accessible to your authenticated Earth Engine account.

# %%
SELECTED_HYLAK_ID = 9526 if INPUT_MODE == "example" else None
# For a custom upload, replace None with the reviewed integer ID from the table.
if isinstance(SELECTED_HYLAK_ID, bool) or not isinstance(SELECTED_HYLAK_ID, int):
    raise ValueError("Set SELECTED_HYLAK_ID to the reviewed integer ID.")
matched = candidates.filter(ee.Filter.eq("Hylak_id", SELECTED_HYLAK_ID))
if matched.size().getInfo() != 1:
    raise ValueError("The selected ID must match exactly one overlapping polygon.")
lake = ee.Feature(matched.first())
print("Selected match overlap (% of custom polygon):",
      matched.first().get("custom_overlap_pct").getInfo())
if candidate_count > 1:
    print("Note: this boundary overlaps multiple HydroLAKES polygons. The output")
    print("applies the selected lake's mapping throughout the custom polygon;")
    print("other lakes may therefore be assigned incorrect elevations.")

product = ee.FeatureCollection(
    "projects/ee-chihsiang/assets/Global_Reservoir/global_A_E_v2"
)
# Accommodate numeric or string index values; refuse ambiguous duplicates.
product_rows = product.filter(ee.Filter.Or(
    ee.Filter.eq("index", SELECTED_HYLAK_ID),
    ee.Filter.eq("index", str(SELECTED_HYLAK_ID)),
))
count = product_rows.size().getInfo()
if count != 1:
    raise ValueError(f"Expected one 3D-LAKES row; found {count}. Check ID and access.")
props = ee.Feature(product_rows.first()).toDictionary(
    ["index", "A", "E", "swo", "swo_elevation"]
).getInfo()
def numeric_list(value, name):
    if isinstance(value, str):
        value = ast.literal_eval(value)
    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError(f"{name} must be a nonempty list.")
    result = [float(item) for item in value]
    if not all(math.isfinite(item) for item in result):
        raise ValueError(f"{name} contains a non-finite value.")
    return result
swo = numeric_list(props.get("swo"), "swo")
elevations = numeric_list(props.get("swo_elevation"), "swo_elevation")
original_area_m2 = numeric_list(props.get("A"), "A (original area)")
original_elevation_m = numeric_list(props.get("E"), "E (original elevation)")
if len(original_area_m2) != len(original_elevation_m):
    raise ValueError("The original area and elevation lists have different lengths.")
if any(area < 0 for area in original_area_m2):
    raise ValueError("The original area list contains a negative value.")
if len(swo) != len(elevations):
    raise ValueError("The SWO and elevation lists have different lengths.")
if len(set(swo)) != len(swo) or any(v < 0 or v > 100 or not v.is_integer() for v in swo):
    raise ValueError("SWO classes must be unique integers from 0 to 100.")
print("Confirmed Hylak_id:", SELECTED_HYLAK_ID)
print("Number of SWO-to-elevation classes:", len(swo))

# %% [markdown]
# ## 4. Map the clipped elevation raster
# Clip to the entire custom polygon. The selected HydroLAKES ID's mapping is
# applied to every matching JRC occurrence pixel in this polygon, including
# pixels from other water bodies. Values are estimated bed elevations (m), not
# water depth. Missing and unmatched occurrence pixels stay masked.

# %%
occurrence = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence")
analysis_polygon = custom_polygon
bathymetry = (occurrence.remap(swo, elevations)
              .rename("elevation_m").clip(analysis_polygon))
vis_min, vis_max = min(elevations), max(elevations)
if vis_min == vis_max:
    vis_min, vis_max = vis_min - 0.5, vis_max + 0.5
m = geemap.Map()
m.add_basemap("SATELLITE")
vis = {
    "min": vis_min, "max": vis_max,
    "palette": ["081d58", "225ea8", "41b6c4", "a1dab4", "ffffcc"]
}
m.add_layer(bathymetry, vis, "Estimated bed elevation (m)")
m.add_colorbar(vis, label="Estimated bed elevation (m)")
m.add_layer(ee.FeatureCollection([lake]).style(**{
    "color": "00FFFF", "fillColor": "00000000", "width": 2
}), {}, "Matched HydroLAKES boundary")
m.add_layer(ee.FeatureCollection([ee.Feature(custom_polygon)]).style(**{
    "color": "FFFF00", "fillColor": "00000000", "width": 2
}), {}, "Custom TWDB boundary")
m.center_object(custom_polygon, 11)
display(m)

# %% [markdown]
# ## 5. Calculate a polygon-specific A–E curve
# Sum pixel areas by SWO class, map classes to estimated elevations, combine
# equal elevations, and cumulatively sum areas from low to high elevation.
# The orange comparison line uses the original Level 1 whole-lake A and E
# values stored in the Earth Engine asset; areas are converted from m² to km².
# This uses the native JRC grid and unweighted pixel-centre inclusion, so the
# fractional occurrence mask does not weight area. It excludes missing and
# unmatched pixels. This is an approximation, not an official 3D-LAKES
# whole-lake A–E product or an independent bathymetric survey.

# %%
class_image = occurrence.remap(swo, swo).rename("swo")
area_and_class = ee.Image.pixelArea().rename("pixel_area_m2").addBands(class_image)
projection = occurrence.projection().getInfo()
grouped = area_and_class.reduceRegion(
    reducer=ee.Reducer.sum().unweighted().group(groupField=1, groupName="swo"),
    geometry=analysis_polygon,
    crs=projection["crs"],
    crsTransform=projection["transform"],
    maxPixels=1e10,
    tileScale=4,
).getInfo()
groups = grouped.get("groups", [])
if not groups:
    raise ValueError("No mapped pixels in the custom polygon on the JRC grid.")
lookup = dict(zip(swo, elevations))
class_table = pd.DataFrame([
    {"swo": float(item["swo"]), "elevation_m": lookup[float(item["swo"])],
     "class_area_m2": float(item["sum"])}
    for item in groups
])
curve = (class_table.groupby("elevation_m", as_index=False)["class_area_m2"]
         .sum().sort_values("elevation_m").reset_index(drop=True))
curve["cumulative_area_m2"] = curve["class_area_m2"].cumsum()
curve["cumulative_area_km2"] = curve["cumulative_area_m2"] / 1e6
display(curve)
print(f"Mapped area: {curve['cumulative_area_km2'].iloc[-1]:.3f} km²")
print(f"Custom polygon area: {custom_area_m2 / 1e6:.3f} km²")
fig, ax = plt.subplots(figsize=(7, 5))
ax.plot(curve["cumulative_area_km2"], curve["elevation_m"], marker="o",
        label="Custom polygon (mapped pixels)")
original_curve = pd.DataFrame({
    "area_km2": [area / 1e6 for area in original_area_m2],
    "elevation_m": original_elevation_m,
}).sort_values("area_km2")
ax.plot(original_curve["area_km2"], original_curve["elevation_m"],
        color="darkorange", linestyle="--", marker="s",
        label="Original Level 1 (whole lake)")
ax.set(xlabel="Area (km²)", ylabel="Elevation (m)",
       title=f"Area–elevation comparison (HydroLAKES {SELECTED_HYLAK_ID})")
ax.grid(True, alpha=0.3)
ax.legend()
plt.show()
curve.to_csv(f"custom_AE_Hylak_{SELECTED_HYLAK_ID}.csv", index=False)
print("Curve CSV saved in the Colab session; download it from the Files panel.")

# %% [markdown]
# ## 6. Optional: export the clipped raster to Google Drive
# Set START_EXPORT to True only when ready to create an Earth Engine export task.

# %%
START_EXPORT = False
DRIVE_FOLDER = "3D_LAKES_exports"
if START_EXPORT:
    task = ee.batch.Export.image.toDrive(
        image=bathymetry.toFloat(),
        description=f"custom_bathymetry_Hylak_{SELECTED_HYLAK_ID}",
        folder=DRIVE_FOLDER,
        fileNamePrefix=f"custom_bathymetry_Hylak_{SELECTED_HYLAK_ID}",
        region=analysis_polygon,
        crs=projection["crs"],
        crsTransform=projection["transform"],
        maxPixels=1e10,
        fileFormat="GeoTIFF",
    )
    task.start()
    print("Export started:", task.id)
    print("Check task.status() or the Earth Engine Tasks tab.")
else:
    print("Export not started. Set START_EXPORT = True to export to Drive.")
