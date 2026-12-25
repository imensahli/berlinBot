
import pytest

from osm_berlin.geo_analysis.domain.area import Area
from osm_berlin.geo_analysis.domain.indicators import (
    CountIndicator,
    PerKm2Indicator,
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


@pytest.mark.parametrize(
    "count, expected",
    [
        (7, 7.0),
        (0, 0.0),
    ],
)
def test_count_indicator(count, expected):
    area = Area(
        key="Mitte",
        area_km2=4.0,
        residents=10_000,
    )

    indicator = CountIndicator()

    assert indicator.calculate(area, count) == expected


@pytest.mark.parametrize(
    "area_km2, count, expected",
    [
        (4.0, 12, 3.0),
        (4.0, 0, 0.0),
        (0.0, 12, None),
        (-2.0, 12, None),
        (float("nan"), 12, None),
    ],
)
def test_per_km2_indicator(area_km2, count, expected):
    area = Area(
        key="Mitte",
        area_km2=area_km2,
        residents=10_000,
    )

    indicator = PerKm2Indicator()
    result = indicator.calculate(area, count)

    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "indicator",
    [
        CountIndicator(),
        PerKm2Indicator(),
        Per10kResidentsIndicator(),
    ],
)
def test_negative_count_raises_error(indicator):
    area = Area(
        key="Mitte",
        area_km2=4.0,
        residents=10_000,
    )

    with pytest.raises(ValueError):
        indicator.calculate(area, -3)
