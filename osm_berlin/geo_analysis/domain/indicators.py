
from abc import ABC, abstractmethod
from math import isfinite

from shapely.lib import area

from osm_berlin.geo_analysis.domain.area import Area, MIN_RESIDENTS


def _validate_count(count: int) -> None:
    """Reject invalid negative facility counts."""
    if count < 0:
        raise ValueError("Facility count cannot be negative")


class Indicator(ABC):
    """Common interface for facility indicators."""

    @abstractmethod
    def calculate(
        self,
        area: Area,
        count: int,
    ) -> float | None:
        pass

    @abstractmethod
    def unit(self) -> str:
        pass

    def unavailable_reason(self, area: Area) -> str:
        return "Indicator cannot be calculated with the available data."


class CountIndicator(Indicator):
    """Total number of mapped facilities."""

    def calculate(
        self,
        area: Area,
        count: int,
    ) -> float | None:
        _validate_count(count)
        return float(count)

    def unit(self) -> str:
        return "facilities"


class PerKm2Indicator(Indicator):
    """Number of mapped facilities per square kilometre."""

    def calculate(
        self,
        area: Area,
        count: int,
    ) -> float | None:
        _validate_count(count)

        if not isfinite(area.area_km2) or area.area_km2 <= 0:
            return None

        return count / area.area_km2

    def unit(self) -> str:
        return "facilities per km²"
    def unavailable_reason(self, area: Area) -> str:
        return "Area size must be a positive, finite value in km²."


class Per10kResidentsIndicator(Indicator):
    """Number of mapped facilities per 10,000 residents."""

    def calculate(
        self,
        area: Area,
        count: int,
    ) -> float | None:
        _validate_count(count)

        if not area.has_valid_population():
            return None

        residents = area.residents
        assert residents is not None

        return (count / residents) * 10_000

    def unit(self) -> str:
        return "facilities per 10,000 residents"
    def unavailable_reason(self, area: Area) -> str:
        if area.residents is None:
            return "Population data is unavailable."

        return (
            f"Population below the minimum threshold "
            f"of {MIN_RESIDENTS} residents."
    )
