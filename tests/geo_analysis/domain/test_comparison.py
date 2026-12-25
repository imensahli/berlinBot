
import pytest

from osm_berlin.geo_analysis.domain.area import Area
from osm_berlin.geo_analysis.domain.indicators import (
    CountIndicator,
    PerKm2Indicator,
    Per10kResidentsIndicator,
)
from osm_berlin.geo_analysis.domain.comparison import compare_areas


def test_compare_two_districts_three_sources():
    mitte = Area("Mitte", 40.0, 10_000)
    pankow = Area("Pankow", 60.0, 20_000)

    result = compare_areas(
        area_a=mitte,
        area_b=pankow,
        counts_a={
            "dog_parks": 4,
            "veterinary": 6,
            "pet_shops": 0,
        },
        counts_b={
            "dog_parks": 7,
            "veterinary": 8,
            "pet_shops": 2,
        },
        indicator=CountIndicator(),
    )

    assert result.area_a == "Mitte"
    assert result.area_b == "Pankow"
    assert result.unit == "facilities"

    dog_parks = result.for_source("dog_parks")

    assert dog_parks.value_a == 4.0
    assert dog_parks.value_b == 7.0
    assert dog_parks.difference == 3.0

    assert result.available_sources() == (
        "dog_parks",
        "veterinary",
        "pet_shops",
    )


def test_missing_source_is_not_zero():
    mitte = Area("Mitte", 40.0, 10_000)
    pankow = Area("Pankow", 60.0, 20_000)

    result = compare_areas(
        area_a=mitte,
        area_b=pankow,
        counts_a={"dog_parks": 0},
        counts_b={},
        indicator=CountIndicator(),
    )

    dog_parks = result.for_source("dog_parks")

    assert dog_parks.value_a == 0.0
    assert dog_parks.value_b is None
    assert dog_parks.difference is None


def test_comparison_with_insufficient_population():
    small = Area("Small District", 2.0, 499)
    large = Area("Large District", 4.0, 500)

    result = compare_areas(
        area_a=small,
        area_b=large,
        counts_a={"veterinary": 3},
        counts_b={"veterinary": 3},
        indicator=Per10kResidentsIndicator(),
    )

    veterinary = result.for_source("veterinary")

    assert veterinary.value_a is None
    assert veterinary.value_b == pytest.approx(60.0)
    assert veterinary.difference is None

def test_both_districts_have_zero_facilities():
    mitte = Area("Mitte", 40.0, 10_000)
    pankow = Area("Pankow", 60.0, 20_000)

    result = compare_areas(
        area_a=mitte,
        area_b=pankow,
        counts_a={"veterinary": 0},
        counts_b={"veterinary": 0},
        indicator=CountIndicator(),
    )

    veterinary = result.for_source("veterinary")

    assert veterinary.value_a == 0.0
    assert veterinary.value_b == 0.0
    assert veterinary.difference == 0.0
    assert "veterinary" in result.available_sources()


def test_negative_facility_count_is_rejected():
    mitte = Area("Mitte", 40.0, 10_000)
    pankow = Area("Pankow", 60.0, 20_000)

    with pytest.raises(ValueError):
        compare_areas(
            area_a=mitte,
            area_b=pankow,
            counts_a={"veterinary": -2},
            counts_b={"veterinary": 5},
            indicator=CountIndicator(),
        )

def test_comparison_with_invalid_area_size():
    mitte = Area("Mitte", 0.0, 10_000)
    pankow = Area("Pankow", 5.0, 20_000)

    result = compare_areas(
        area_a=mitte,
        area_b=pankow,
        counts_a={"dog_parks": 4},
        counts_b={"dog_parks": 10},
        indicator=PerKm2Indicator(),
    )

    dog_parks = result.for_source("dog_parks")

    assert dog_parks.value_a is None
    assert dog_parks.value_b == pytest.approx(2.0)
    assert dog_parks.difference is None

def test_insufficient_population_has_explanation():
    mitte = Area("Mitte", 40.0, 499)
    pankow = Area("Pankow", 60.0, 10_000)

    result = compare_areas(
        area_a=mitte,
        area_b=pankow,
        counts_a={"veterinary": 3},
        counts_b={"veterinary": 5},
        indicator=Per10kResidentsIndicator(),
    )

    veterinary = result.for_source("veterinary")

    assert veterinary.value_a is None
    assert "population" in veterinary.reason_a.lower()
    assert "500" in veterinary.reason_a
    assert veterinary.reason_b is None