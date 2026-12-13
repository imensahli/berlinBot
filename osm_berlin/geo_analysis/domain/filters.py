
"""
Domain logic for filtering OpenStreetMap places.

These functions do not depend on Streamlit,
Folium, databases or file operations.

They can be reused by different parts of the app.
"""


def _split_values(series):
    """
    Split multi-valued OSM attributes.

    Example:
        "italian;pizza" -> ["italian", "pizza"]

    OSM attributes can contain multiple values
    separated by semicolons.
    """
    return (
        series.fillna("")
        .astype(str)
        .str.split(";")
        .apply(
            lambda values: [
                value.strip()
                for value in values
                if value.strip()
            ]
        )
    )


def filter_category(gdf, col, category):
    """
    Return objects matching the selected category.

    Parameters:
        gdf: DataFrame or GeoDataFrame of OSM places
        col: Column containing category information
        category: Selected category, e.g. "pet_shop"

    Returns:
        Filtered copy of the input data.
    """

    # "All" means we do not filter any objects.
    if category == "All":
        return gdf.copy()

    # If the category column does not exist,
    # return an empty DataFrame with the same columns.
    if not col or col not in gdf.columns:
        return gdf.iloc[0:0].copy()

    # Split values such as "italian;pizza".
    values = _split_values(gdf[col])

    # Select rows containing the requested category.
    mask = values.apply(
        lambda items: category in items
    )

    return gdf.loc[mask].copy()
