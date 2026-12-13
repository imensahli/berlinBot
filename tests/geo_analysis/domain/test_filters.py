
"""Unit tests for OSM category filtering."""

import pandas as pd

from osm_berlin.geo_analysis.domain.filters import filter_category


def test_filter_multivalued_category():
    """Check that semicolon-separated categories work."""

    df = pd.DataFrame({
        "name": ["Restaurant A", "Restaurant B"],
        "cuisine": ["italian;pizza", "greek"]
    })

    result = filter_category(df, "cuisine", "pizza")

    assert result["name"].tolist() == ["Restaurant A"]


def test_filter_all():
    """Check that All returns every location."""

    df = pd.DataFrame({
        "name": ["Dog Park", "Pet Shop", "Vet Clinic"],
        "type": ["dog_park", "pet_shop", "veterinary"]
    })

    result = filter_category(df, "type", "All")

    assert len(result) == 3


def test_filter_pet_shop():
    """Check that only pet shops are selected."""

    df = pd.DataFrame({
        "name": ["Dog Park A", "Pet Shop B", "Vet C"],
        "type": ["dog_park", "pet_shop", "veterinary"]
    })

    result = filter_category(df, "type", "pet_shop")

    assert result["name"].tolist() == ["Pet Shop B"]


def test_missing_column():
    """Check that a missing category column is handled."""

    df = pd.DataFrame({
        "name": ["Dog Park A", "Vet Clinic B"]
    })

    result = filter_category(df, "type", "pet_shop")

    assert result.empty
