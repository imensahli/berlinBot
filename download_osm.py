"""
Downloads one csv file per OSM data source defined in config.py (Task 1).

Usage:
    python download_osm.py                 # all sources
    python download_osm.py Restaurants     # only one source (menu label)

The app never calls the Overpass API itself: run this script once, commit the csv files.
"""
import os
import sys
import json
import datetime
import time
import pandas as pd
import osmnx as ox

from config import pdict


# Increase timeout and rotate Overpass mirrors on 502/504 errors
ox.settings.requests_timeout = 180
OVERPASS_MIRRORS = [
    "https://overpass-api.de/api",
    "https://overpass.kumi.systems/api",
    "https://maps.mail.ru/osm/tools/overpass/api",
]

# Columns that are kept (if they exist for the downloaded objects)
KEEP = ["name", "cuisine", "brand", "operator", "access", "surface", "opening_hours", "wheelchair", "addr:postcode"]


def fetch_with_retry(place, tags, max_retries=5):
    """Fetch OSM features with exponential backoff and mirror rotation on 502/504 errors."""
    wait = 5
    for attempt in range(max_retries):
        ox.settings.overpass_url = OVERPASS_MIRRORS[attempt % len(OVERPASS_MIRRORS)]
        try:
            print(f"  Attempt {attempt + 1}/{max_retries} using {ox.settings.overpass_url}...")
            return ox.features_from_place(place, tags=tags)
        except Exception as e:
            print(f"  Server busy ({type(e).__name__}). Retrying in {wait}s...")
            time.sleep(wait)
            wait *= 2
    raise RuntimeError(f"Failed to download {tags} after {max_retries} attempts.")




def download_source(label, cfg):
    """Downloads all OSM objects of one source and stores them as csv (one point per object)"""
    print("Downloading:", label, cfg["tags"])
    gdf = fetch_with_retry("Berlin, Germany", tags=cfg["tags"])

    # 1. Reset index and normalize the first two columns to "osm_type" and "osm_id"
    gdf = gdf.reset_index()
    cols = list(gdf.columns)
    cols[0] = "osm_type"
    cols[1] = "osm_id"
    gdf.columns = cols

    # 2. Compute centroid in metric CRS (EPSG:25833), then reproject to lat/lon (EPSG:4326)
    centroids_metric = gdf.to_crs(pdict["crs_metric"]).geometry.centroid
    centroids_geo = centroids_metric.to_crs(pdict["crs_geo"])
    gdf["lat"] = centroids_geo.y
    gdf["lon"] = centroids_geo.x

    # 3. Ensure all KEEP columns and the source's subcat column exist
    required_tags = list(dict.fromkeys(KEEP + [cfg["subcat"]]))
    for col in required_tags:
        if col not in gdf.columns:
            gdf[col] = pd.NA

    # 4. Select final columns, remove duplicates, and save as semicolon-separated CSV
    out_cols = ["osm_type", "osm_id", "lat", "lon"] + required_tags
    df_out = gdf[out_cols].drop_duplicates(subset=["osm_type", "osm_id"])

    out_path = os.path.join("datasets", cfg["file"])
    df_out.to_csv(out_path, sep=";", index=False, encoding="utf-8")
    print(f"Saved {len(df_out)} rows to {out_path}")


def write_info(label):
    """Remember the download date per source (shown in the app)"""
    path = "datasets/" + pdict["file_info"]
    info = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            info = json.load(f)
    info[label] = datetime.date.today().isoformat()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)


if __name__ == "__main__":
    labels = sys.argv[1:] or list(pdict["sources"].keys())
    for i, label in enumerate(labels):
        download_source(label, pdict["sources"][label])
        write_info(label)
        if i < len(labels) - 1:
            time.sleep(3)
