import os
import json

import numpy                         as np
import pandas                        as pd
import geopandas                     as gpd
import folium
from folium.plugins                  import HeatMap, MarkerCluster
from branca.colormap                 import LinearColormap
import streamlit                     as st
from streamlit_folium                import st_folium

import core.HelperTools              as ht
import core.chat                     as chat
from config                          import pdict as CFG      # only for CRS and thresholds


# =============================================================================
# 1) Loading
# =============================================================================
@st.cache_data
def load_areas(file, key):
    """Polygons (PLZ or Bezirk) from WKT csv -> GeoDataFrame (one row per area, EPSG:4326)"""
    df = pd.read_csv("datasets/" + file, sep=";")
    geom_col = "geometry" if "geometry" in df.columns else ("WKT" if "WKT" in df.columns else df.columns[-1])
    gdf = gpd.GeoDataFrame(df, geometry=gpd.GeoSeries.from_wkt(df[geom_col]), crs=CFG["crs_geo"])
    if key == "PLZ":
        gdf[key] = pd.to_numeric(gdf[key], errors="coerce").astype("Int64")
    gdf = gdf[[key, "geometry"]].dropna(subset=[key, "geometry"])
    gdf = gdf.dissolve(by=key, as_index=False)
    return gdf


@st.cache_data
def load_osm_points(file):
    """OSM csv (written by download_osm.py) -> GeoDataFrame of Points (EPSG:4326)"""
    df = pd.read_csv("datasets/" + file, sep=";", dtype={"addr:postcode": "string"})
    df = df.dropna(subset=["lat", "lon"]).copy()
    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["lon"], df["lat"]),
        crs=CFG["crs_geo"],
    )
    return gdf


@ht.timer
def preprop_resid(dfr):
    """Preprocessing plz_einwohner.csv: only PLZ and residents, only Berlin range"""
    d = dfr.loc[:, ["plz", "einwohner"]].rename(columns={"plz": "PLZ", "einwohner": "Einwohner"})
    return d[(d["PLZ"] > 10000) & (d["PLZ"] < 14200)].reset_index(drop=True)


# =============================================================================
# 2) Spatial join and category filter
# =============================================================================
def assign_area(gdf_points, gdf_areas, key):
    """Spatial join: adds column <key> (PLZ / Bezirk) to every point. NaN = outside of all areas.
    Points exactly on a border can match twice -> only the first match is kept."""
    joined = gpd.sjoin(gdf_points, gdf_areas[[key, "geometry"]], how="left", predicate="within")
    joined = joined[~joined.index.duplicated(keep="first")]
    if "index_right" in joined.columns:
        joined = joined.drop(columns=["index_right"])
    return joined


def _split_values(series):
    """'italian;pizza' -> ['italian', 'pizza'] (empty list if missing)"""
    return series.fillna("").astype(str).str.split(";").apply(lambda v: [x.strip() for x in v if x.strip()])


def category_options(gdf, col, n=10):
    """The n most frequent values of a (multi-valued) attribute, for the dependent menu"""
    if col not in gdf.columns:
        return []
    exploded = _split_values(gdf[col]).explode().dropna()
    if exploded.empty:
        return []
    return exploded.value_counts().head(n).index.tolist()


def filter_category(gdf, col, category):
    """Keeps objects that have <category> among their values (cuisine=italian;pizza counts for both)"""
    if category == "All" or col not in gdf.columns:
        return gdf
    vals = _split_values(gdf[col])
    mask = vals.apply(lambda lst: category in lst)
    return gdf[mask].copy()

# =============================================================================
# 3) Indicators
# =============================================================================
def residents_by_area(df_res, gdf_plz, gdf_dis, key):
    """Residents per PLZ or per Bezirk (columns <key>, Einwohner)."""
    if key == "PLZ":
        merged = gdf_plz[["PLZ"]].merge(df_res[["PLZ", "Einwohner"]], on="PLZ", how="left")
        return merged[["PLZ", "Einwohner"]]
    else:
        # Approximation: assign each PLZ polygon by its metric centroid (EPSG:25833)
        # to the nearest Bezirk polygon and sum PLZ residents per Bezirk.
        plz_with_res = gdf_plz[["PLZ", "geometry"]].merge(df_res[["PLZ", "Einwohner"]], on="PLZ", how="left")
        plz_metric = plz_with_res.to_crs(CFG["crs_metric"]).copy()
        plz_metric["geometry"] = plz_metric.geometry.centroid
        dis_metric = gdf_dis[["Bezirk", "geometry"]].to_crs(CFG["crs_metric"])
        joined = gpd.sjoin_nearest(plz_metric, dis_metric, how="left")
        joined = joined[~joined.index.duplicated(keep="first")]
        res_dis = joined.groupby("Bezirk", as_index=False)["Einwohner"].sum()
        return gdf_dis[["Bezirk"]].merge(res_dis, on="Bezirk", how="left")


def aggregate(gdf_points, gdf_areas, key, indicator, residents):
    """One row per area (also areas without objects = 0) with columns count, area_km2, Einwohner, value"""
    counts = gdf_points.dropna(subset=[key]).groupby(key).size().rename("count").reset_index()

    agg = gdf_areas[[key, "geometry"]].merge(counts, on=key, how="left")
    agg["count"] = agg["count"].fillna(0).astype(int)

    # Area in km2 computed in metric CRS (EPSG:25833)
    agg["area_km2"] = agg.to_crs(CFG["crs_metric"]).geometry.area / 1e6

    # Merge residents
    agg = agg.merge(residents[[key, "Einwohner"]], on=key, how="left")

    # Compute selected indicator
    if indicator == "Number":
        agg["value"] = agg["count"].astype(float)
    elif indicator == "Number per km2":
        agg["value"] = np.where(agg["area_km2"] > 0, agg["count"] / agg["area_km2"], np.nan)
    elif indicator == "Number per 10,000 residents":
        valid_res = agg["Einwohner"].notna() & (agg["Einwohner"] >= CFG["min_residents"])
        agg["value"] = np.where(valid_res, (agg["count"] / agg["Einwohner"]) * 10000.0, np.nan)
    else:
        agg["value"] = np.nan

    return agg


# =============================================================================
# 4) Data quality
# =============================================================================
def quality_report(gdf_points, gdf_areas, subcat=None):
    """Automatic checks of one OSM file. Expects column 'PLZ' (from assign_area). Returns DataFrame."""
    total = len(gdf_points)
    if total == 0:
        return pd.DataFrame([{"Check": "Number of objects", "Result": "0"}])

    # 1. Share without name
    no_name = gdf_points["name"].isna() | (gdf_points["name"].astype(str).str.strip() == "")
    pct_no_name = f"{no_name.mean() * 100:.1f}% ({int(no_name.sum())})"

    # 2. Share without subcat
    if subcat and subcat in gdf_points.columns:
        no_sub = gdf_points[subcat].isna() | (gdf_points[subcat].astype(str).str.strip() == "")
        pct_no_sub = f"{no_sub.mean() * 100:.1f}% ({int(no_sub.sum())})"
    else:
        pct_no_sub = "N/A"

    # 3. Near-duplicates (same normalized name, distance < dup_distance_m in EPSG:25833)
    pts_m = gdf_points.to_crs(CFG["crs_metric"]).copy()
    pts_m["_norm_name"] = pts_m["name"].fillna("").astype(str).str.strip().str.lower()
    named = pts_m[pts_m["_norm_name"] != ""].copy()
    dup_ids = set()
    if len(named) > 1:
        # Self spatial join within dup_distance_m
        pairs = gpd.sjoin_nearest(
            named[["_norm_name", "geometry"]],
            named[["_norm_name", "geometry"]],
            how="inner",
            max_distance=CFG["dup_distance_m"],
            distance_col="_dist",
        )
        # Keep pairs with different index and identical normalized name
        same_name_pairs = pairs[
            (pairs.index != pairs["index_right"])
            & (pairs["_norm_name_left"] == pairs["_norm_name_right"])
        ]
        dup_ids = set(same_name_pairs.index)

    # 4. Points outside Berlin (PLZ is NaN)
    outside = int(gdf_points["PLZ"].isna().sum())

    # 5. Implausible coordinates outside Berlin bounding box
    lat_min, lat_max = CFG["berlin_lat"]
    lon_min, lon_max = CFG["berlin_lon"]
    implausible = int(
        (
            (gdf_points["lat"] < lat_min)
            | (gdf_points["lat"] > lat_max)
            | (gdf_points["lon"] < lon_min)
            | (gdf_points["lon"] > lon_max)
        ).sum()
    )

    # 6. Share with addr:postcode and consistency with spatial-join PLZ
    if "addr:postcode" in gdf_points.columns:
        raw_pc = gdf_points["addr:postcode"].fillna("").astype(str).str.strip()
        has_pc = raw_pc != ""
        share_has_pc = f"{has_pc.mean() * 100:.1f}% ({int(has_pc.sum())})"

        both = gdf_points[has_pc & gdf_points["PLZ"].notna()].copy()
        if len(both) > 0:
            tag_plz = pd.to_numeric(raw_pc[both.index], errors="coerce")
            matches = (tag_plz == both["PLZ"]).sum()
            pc_match_str = f"{(matches / len(both)) * 100:.1f}% ({int(matches)}/{len(both)})"
        else:
            pc_match_str = "N/A"
    else:
        share_has_pc = "0.0% (0)"
        pc_match_str = "N/A"

    # 7. PLZ areas without any object
    present_plz = set(gdf_points["PLZ"].dropna().unique())
    all_plz = set(gdf_areas["PLZ"].dropna().unique())
    empty_plz = len(all_plz - present_plz)

    rows = [
        {"Check": "Number of objects", "Result": str(total)},
        {"Check": "Without name", "Result": pct_no_name},
        {"Check": f"Without {subcat or 'category'}", "Result": pct_no_sub},
        {"Check": f"Near-duplicates (same name, <{CFG['dup_distance_m']} m)", "Result": str(len(dup_ids))},
        {"Check": "Outside Berlin polygons (PLZ missing)", "Result": str(outside)},
        {"Check": "Implausible coordinates", "Result": str(implausible)},
        {"Check": "With addr:postcode tag", "Result": share_has_pc},
        {"Check": "addr:postcode matches spatial PLZ", "Result": pc_match_str},
        {"Check": "PLZ areas without any object", "Result": f"{empty_plz} of {len(all_plz)}"},
    ]
    return pd.DataFrame(rows)


# =============================================================================
# 5) Map
# =============================================================================
def make_map(gdf_points, gdf_agg, maptype, key="PLZ", colors=("yellow", "red"), caption="Value"):
    """Folium map: choropleth (areas), heatmap or marker clusters (single points)"""
    m = folium.Map(location=[52.52, 13.40], zoom_start=10, tiles="OpenStreetMap")

    if maptype == "Choropleth":
        valid_vals = gdf_agg["value"].dropna()
        vmin = float(valid_vals.min()) if not valid_vals.empty else 0.0
        vmax = float(valid_vals.max()) if not valid_vals.empty else 1.0
        if vmin == vmax:
            vmax = vmin + 1.0

        colormap = LinearColormap(colors=list(colors), vmin=vmin, vmax=vmax, caption=caption)

        # Prepare clean display columns for tooltip
        display_gdf = gdf_agg.copy()
        display_gdf["value_fmt"] = display_gdf["value"].apply(
            lambda x: f"{x:.2f}" if pd.notna(x) else "n/a (< min residents)"
        )
        display_gdf["Einwohner_fmt"] = display_gdf["Einwohner"].apply(
            lambda x: f"{int(x):,}" if pd.notna(x) else "n/a"
        )

        def style_fn(feature):
            val = feature["properties"].get("value")
            if val is None or pd.isna(val):
                fill = "#cccccc"
            else:
                fill = colormap(val)
            return {
                "fillColor": fill,
                "color": "#444444",
                "weight": 1,
                "fillOpacity": 0.65,
            }

        tooltip = folium.GeoJsonTooltip(
            fields=[key, "count", "Einwohner_fmt", "value_fmt"],
            aliases=[f"{key}:", "Count:", "Residents:", f"{caption}:"],
            localize=True,
        )

        folium.GeoJson(
            display_gdf.to_json(),
            style_function=style_fn,
            tooltip=tooltip,
        ).add_to(m)
        colormap.add_to(m)

    elif maptype == "Heatmap":
        coords = gdf_points[["lat", "lon"]].dropna().values.tolist()
        if coords:
            HeatMap(coords, radius=12, blur=15).add_to(m)

    else:  # Point map (clusters)
        cluster = MarkerCluster().add_to(m)
        for _, row in gdf_points.dropna(subset=["lat", "lon"]).iterrows():
            label = str(row["name"]) if pd.notna(row.get("name")) and str(row["name"]).strip() else "Unnamed"
            folium.Marker(
                location=[row["lat"], row["lon"]],
                tooltip=label,
            ).add_to(cluster)

    return m


# =============================================================================
# 6) Streamlit app
# =============================================================================
@st.cache_data(show_spinner="Loading data and assigning areas ...")
def prepare_source(label, pdict):
    """Loads one OSM source, assigns PLZ and Bezirk (spatial join) and runs the quality check"""
    cfg = pdict["sources"][label]
    plz = load_areas(pdict["file_plz"], "PLZ")
    dis = load_areas(pdict["file_dis"], "Bezirk")
    pts = load_osm_points(cfg["file"])
    pts = assign_area(pts, plz, "PLZ")
    pts = assign_area(pts, dis, "Bezirk")
    return pts, plz, dis, quality_report(pts, plz, cfg["subcat"])


def _download_date(pdict, label):
    path = "datasets/" + pdict["file_info"]
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f).get(label, "unknown")
    return "unknown"


@ht.timer
def make_streamlit_app(pdict, df_residents):
    """Makes Streamlit App: Pet-friendly OSM Explorer for Berlin"""
    st.set_page_config(page_title="Berlin Dog & Pet-Friendly Guide", page_icon="🐕", layout="wide")
    st.title("🐕 Berlin Dog & Pet-Friendly Neighborhood Guide")
    st.caption(
        "Compare off-leash dog parks, veterinary clinics, and pet shops across Berlin postal codes (PLZ) and districts."
    )

    # ---- Menu 1: data source ------------------------------------------------
    src = st.sidebar.selectbox("What are you looking for?", list(pdict["sources"].keys()))
    cfg = pdict["sources"][src]
    if not os.path.exists("datasets/" + cfg["file"]):
        st.error("File datasets/" + cfg["file"] + " not found. Run:  python download_osm.py \"" + src + "\"")
        return
    pts, plz, dis, quality = prepare_source(src, pdict)

    # ---- Menu 2: category filter (depends on menu 1) ------------------------
    subcat_col = cfg["subcat"]
    cat_opts = ["All"] + category_options(pts, subcat_col, n=pdict["top_n_category"])
    cat = st.sidebar.selectbox(f"Filter by {subcat_col}", cat_opts, key="cat_" + src)

    # ---- Menus 3-5 (tailored defaults for residential comparison) -----------
    area_label = st.sidebar.selectbox("Compare by area", list(pdict["areas"].keys()), index=0)
    default_ind_idx = pdict["indicators"].index("Number per 10,000 residents") if "Number per 10,000 residents" in pdict["indicators"] else 0
    ind        = st.sidebar.selectbox("Comparison metric", pdict["indicators"], index=default_ind_idx)
    mtype      = st.sidebar.selectbox("Map view", pdict["maptypes"], index=0)
    color_name = st.sidebar.selectbox("Color palette", list(pdict["colorscales"].keys()), index=0)

    key = pdict["areas"][area_label]
    gdf_areas = plz if key == "PLZ" else dis

    pts_f = filter_category(pts, subcat_col, cat)
    if pts_f.empty:
        st.warning("No locations match the selected filter.")
        return

    res = residents_by_area(df_residents, plz, dis, key)
    agg = aggregate(pts_f, gdf_areas, key, ind, res)

    # ---- Key figures (4 cards: Total, Gaps, Best Supplied, Most Underserved) -
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"{src} mapped", f"{len(pts_f):,}")
    empty_areas = int((agg["count"] == 0).sum())
    c2.metric(f"{key} areas with 0", f"{empty_areas} / {len(agg)}")

    valid_agg = agg.dropna(subset=["value"])
    if not valid_agg.empty:
        top_row = valid_agg.sort_values("value", ascending=False).iloc[0]
        top_val = f"{int(top_row['value'])}" if ind == "Number" else f"{top_row['value']:.2f}"
        c3.metric(f"Best supplied {key}", f"{top_row[key]} ({top_val})")

        non_zero = valid_agg[valid_agg["count"] > 0]
        if not non_zero.empty:
            low_row = non_zero.sort_values("value", ascending=True).iloc[0]
            low_val = f"{int(low_row['value'])}" if ind == "Number" else f"{low_row['value']:.2f}"
            c4.metric(f"Lowest non-zero {key}", f"{low_row[key]} ({low_val})")
        else:
            c4.metric(f"Lowest non-zero {key}", "N/A")
    else:
        c3.metric(f"Best supplied {key}", "N/A")
        c4.metric(f"Lowest non-zero {key}", "N/A")

    # ---- Map ----------------------------------------------------------------
    m = make_map(
        pts_f,
        agg,
        mtype,
        key=key,
        colors=pdict["colorscales"][color_name],
        caption=ind,
    )
    st_folium(m, width=1000, height=600, returned_objects=[])
    st.caption(f"© OpenStreetMap contributors · Downloaded: {_download_date(pdict, src)}")

    # ---- Expanders: Table & Data Quality ------------------------------------
    with st.expander("Top 3 neighborhoods & full comparison table"):
        tbl = agg.drop(columns="geometry").sort_values("value", ascending=False, na_position="last").copy()
        tbl["area_km2"] = tbl["area_km2"].round(2)
        st.markdown("**Top 3 neighborhoods**")
        st.dataframe(tbl.head(3), use_container_width=True, hide_index=True)

        st.markdown("**All areas**")
        st.dataframe(tbl, use_container_width=True, hide_index=True)
        csv_bytes = tbl.to_csv(index=False, sep=";").encode("utf-8")
        st.download_button(
            label="Download table as CSV",
            data=csv_bytes,
            file_name=f"berlin_{src.lower().replace(' ', '_')}_{key.lower()}.csv",
            mime="text/csv",
        )

    with st.expander("Data quality & OSM completeness"):
        st.dataframe(quality, use_container_width=True, hide_index=True)

    # ---- Chat assistant (LLM) - provided, see core/chat.py -------------------
    ctx = chat.build_context(src, cat, area_label, ind, mtype, key, pts_f, agg, quality)
    chat.render_chat(ctx, pdict)

