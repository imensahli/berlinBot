
import pytest

from osm_berlin.geo_analysis.domain.area import Area
from osm_berlin.geo_analysis.domain.indicators import (
    Per10kResidentsIndicator,
)


@pytest.mark.parametrize(
    "residents, count, expected",
    [
        (10_000, 50, 50.0),
        (500, 3, 60.0),
        (499, 3, None),
        (None, 3, None),
        (10_000, 0, 0.0),
    ],
)
def test_per_10k_residents_indicator(residents, count, expected):
    area = Area(
        key="Mitte",
        area_km2=39.47,
        residents=residents,
    )

    indicator = Per10kResidentsIndicator()
    result = indicator.calculate(area, count)

    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)
