# %% [markdown]
# [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ChiHsiang-67/3D-LAKES/blob/main/3D_LAKES_VDatum_Colab.ipynb)
#
# # Example: transform a 3D-LAKES A–E curve to NAVD88
#
# This example uses the original Level 1 A–E points for Lake Conroe, Texas
# (HydroLAKES ID 9526). It calls NOAA VDatum to demonstrate a transformation
# from ITRF2014 ellipsoidal heights to NAVD88 heights using GEOID18 and
# NAD83(2011). No Earth Engine login or polygon upload is needed.
#
# **Important:** The source and target epochs below are illustrative, not
# verified observation epochs. All curve points use one representative
# location (the HydroLAKES outlet), not their actual measurement locations.
# The transformed values are an approximation for demonstration, not
# survey-grade results. For scientific use, supply independently verified
# source coordinates and epochs; transform spatial data at their own locations.
#
# GEOID18 is designed for NAD83(2011) ellipsoidal heights, not direct
# subtraction from ITRF2014. VDatum handles the frame transformation and the
# geoid model together; this is more than a single geoid offset.
#
# References:
# - NOAA VDatum API: https://vdatum.noaa.gov/docs/services.html
# - NOAA GEOID18: https://geodesy.noaa.gov/GEOID/GEOID18/geoid18_tech_details.shtml
# - 3D-LAKES: https://doi.org/10.1038/s41597-025-05911-y

# %%
import json
import math
import urllib.error
import urllib.parse
import urllib.request

import matplotlib.pyplot as plt
import pandas as pd

# %% [markdown]
# ## 1. Choose a location, epochs, and destination
#
# The sample longitude and latitude below are the Lake Conroe HydroLAKES
# pour-point coordinates from the 3D-LAKES ST table. They are used as an
# approximate ITRF2014 position here; their exact realization and coordinate
# epoch are not established by the table. The epochs are explicit assumptions
# for illustration only, not established measurement dates. Both values must
# be reviewed for your own data. TARGET_EPOCH is a coordinate epoch, not
# automatically the measurement date.
#
# NAVD88/GEOID18 is appropriate for this CONUS example. To use another datum,
# first confirm coverage, source and target frames, units, epochs, and any
# geoid model with the VDatum documentation. Not every datum is available at
# every location, and the VDatum service is primarily for U.S. areas. The API
# returns target coordinates as well as height; this
# notebook does not transform polygon geometry or recompute horizontal areas.

# %%
HYLAK_ID = 9526
LONGITUDE_DEG = -95.564583
LATITUDE_DEG = 30.360417
SOURCE_EPOCH = 2020.0  # ASSUMED for demonstration; replace with verified epoch.
TARGET_EPOCH = 2010.0  # Example coordinate epoch, not the observation date.
TARGET_HORIZONTAL_FRAME = "NAD83_2011"
TARGET_VERTICAL_FRAME = "NAVD88"
TARGET_GEOID_MODEL = "geoid18"
VDATUM_REGION = "contiguous"

# %% [markdown]
# ## 2. Original Level 1 A–E points
#
# The values below are the original A and E fields for HydroLAKES 9526 in the
# Earth Engine asset
# `projects/ee-chihsiang/assets/Global_Reservoir/global_A_E_v2`. They were
# checked against the original Level 1 JSON. Areas are square metres; elevation
# is metres above the WGS84 ellipsoid in ITRF2014. For a different lake,
# replace both lists and the location/epoch information together.

# %%
area_m2 = [
    42679222.08973929, 43056533.45883911, 43153161.24014019,
    43622813.037185, 44282713.484464034, 44614642.01977247,
    44807111.719303705, 45294299.792867675,
]
ellipsoid_height_m = [
    31.567989349365234, 31.777011235555012, 31.859078725179035,
    31.982558144463432, 32.02892599105835, 32.21522521972656,
    32.279308795928955, 32.53269958496094,
]
if not area_m2 or len(area_m2) != len(ellipsoid_height_m):
    raise ValueError("Area and elevation must be nonempty lists of equal length.")
if any(not math.isfinite(float(x)) for x in area_m2 + ellipsoid_height_m):
    raise ValueError("Area and elevation values must be finite numbers.")
if any(x < 0 for x in area_m2):
    raise ValueError("Area values must be nonnegative.")

# %% [markdown]
# ## 3. Transform each elevation with NOAA VDatum
#
# This sends one HTTPS request per A–E point. VDatum performs the horizontal
# frame and vertical datum transformation; the example supplies the source
# height, coordinates and both assumed epochs explicitly. Do not manually
# subtract a GEOID18 value from the original ITRF2014 height.
#
# VDatum's reported vertical uncertainty is a service/model figure and does
# not include all uncertainty from the 3D-LAKES estimates, representative
# location, epoch assumptions, or all other sources of error. Requests can
# fail if the service is unavailable, a datum is unsupported at the location,
# or a coordinate is outside the model's coverage.

# %%
VDATUM_URL = "https://vdatum.noaa.gov/vdatumweb/api/convert"
if not (-180 <= LONGITUDE_DEG <= 180 and -90 <= LATITUDE_DEG <= 90):
    raise ValueError("Longitude and latitude must be in degrees.")
if not all(math.isfinite(float(e)) and 1900 <= float(e) <= 2100
           for e in (SOURCE_EPOCH, TARGET_EPOCH)):
    raise ValueError("Set explicit, valid decimal-year coordinate epochs.")

def transform_height_vdatum(height_m):
    params = {
        "s_x": LONGITUDE_DEG,
        "s_y": LATITUDE_DEG,
        "s_z": height_m,
        "region": VDATUM_REGION,
        "s_h_frame": "ITRF2014",
        "s_coor": "geo",
        "s_v_frame": "ITRF2014",
        "s_v_unit": "m",
        "s_v_elevation": "height",
        "t_h_frame": TARGET_HORIZONTAL_FRAME,
        "t_coor": "geo",
        "t_v_frame": TARGET_VERTICAL_FRAME,
        "t_v_unit": "m",
        "t_v_elevation": "height",
        "t_v_geoid": TARGET_GEOID_MODEL,
        "epoch_in": SOURCE_EPOCH,
        "epoch_out": TARGET_EPOCH,
    }
    url = VDATUM_URL + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            result = json.load(response)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError("NOAA VDatum request failed; check service availability.") from exc
    if result.get("error") or result.get("t_z") is None:
        raise ValueError(f"VDatum returned no transformed height: {result}")
    if result.get("t_v_frame", "").upper() != TARGET_VERTICAL_FRAME.upper():
        raise ValueError(f"VDatum did not return the requested target datum: {result}")
    if result.get("t_h_frame", "").upper() != TARGET_HORIZONTAL_FRAME.upper():
        raise ValueError(f"VDatum did not return the requested target frame: {result}")
    try:
        values = {key: float(result[key]) for key in ("t_x", "t_y", "t_z")}
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"VDatum returned nonnumeric target coordinates: {result}") from exc
    if not all(math.isfinite(value) for value in values.values()):
        raise ValueError(f"VDatum returned non-finite target coordinates: {result}")
    return result, values

rows = []
for i, (area, height) in enumerate(zip(area_m2, ellipsoid_height_m), start=1):
    result, target = transform_height_vdatum(height)
    rows.append({
        "Hylak_id": HYLAK_ID,
        "area_m2_unchanged": area,
        "source_ellipsoid_height_m": height,
        "source_longitude_deg_approx": LONGITUDE_DEG,
        "source_latitude_deg_approx": LATITUDE_DEG,
        "source_reference_frame": "ITRF2014",
        "target_height_m": target["t_z"],
        "target_longitude_deg": target["t_x"],
        "target_latitude_deg": target["t_y"],
        "vdatum_reported_uncertainty_m": result.get("uncertainty"),
        "source_epoch_assumed": SOURCE_EPOCH,
        "target_epoch_assumed": TARGET_EPOCH,
        "target_horizontal_frame": TARGET_HORIZONTAL_FRAME,
        "target_vertical_frame": TARGET_VERTICAL_FRAME,
        "target_geoid_model": TARGET_GEOID_MODEL,
        "vdatum_region": VDATUM_REGION,
    })
    print(f"Converted point {i}/{len(area_m2)}")
converted = pd.DataFrame(rows).sort_values("area_m2_unchanged").reset_index(drop=True)
display(converted)

# %% [markdown]
# ## 4. Compare the original and transformed curves
#
# The area values are unchanged. The orange heights reflect the example's
# stated transformation, approximate input position, and assumed epochs.

# %%
fig, ax = plt.subplots(figsize=(8, 5))
area_km2 = converted["area_m2_unchanged"] / 1e6
ax.plot(area_km2, converted["source_ellipsoid_height_m"], "o-",
        label="Original: ITRF2014 ellipsoid height")
ax.plot(area_km2, converted["target_height_m"], "s--",
        label=f"Transformed: {TARGET_VERTICAL_FRAME} (illustrative)")
ax.set(xlabel="Area (km²)", ylabel="Elevation (m)",
       title=f"Lake Conroe A–E datum example (HydroLAKES {HYLAK_ID})")
ax.grid(True, alpha=0.3)
ax.legend()
plt.show()

output_name = f"lake_{HYLAK_ID}_vdatum_example.csv"
converted.to_csv(output_name, index=False)
print(f"Saved {output_name} in this Colab session. Download it from the Files panel.")
print("Example only: verify the representative coordinates and epochs before use.")
