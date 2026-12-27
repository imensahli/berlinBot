
import pytest

from osm_berlin.geo_analysis.domain.point_of_interest import (
    PointOfInterest,
)


def test_poi_with_valid_coordinates():
    poi = PointOfInterest(
        osm_id="12345",
        source="veterinary",
        lat=52.52,
        lon=13.40,
    )

    assert poi.has_coordinates() is True


@pytest.mark.parametrize(
    "lat, lon",
    [
        (None, 13.40),
        (52.52, None),
        (None, None),
        (95.0, 13.40),
        (52.52, 200.0),
        (float("nan"), 13.40),
        (52.52, float("inf")),
    ],
)
def test_poi_with_invalid_coordinates(lat, lon):
    poi = PointOfInterest(
        osm_id="12345",
        source="dog_parks",
        lat=lat,
        lon=lon,
    )

    assert poi.has_coordinates() is False


def test_poi_preserves_source():
    poi = PointOfInterest(
        osm_id="12345",
        source="pet_shops",
        lat=52.52,
        lon=13.40,
    )

    assert poi.source == "pet_shops"