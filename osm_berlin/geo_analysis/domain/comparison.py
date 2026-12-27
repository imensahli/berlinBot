
from collections.abc import Mapping
from dataclasses import dataclass

from osm_berlin.geo_analysis.domain.area import Area
from osm_berlin.geo_analysis.domain.indicators import Indicator


@dataclass(frozen=True)
class SourceComparison:
    source: str
    value_a: float | None
    value_b: float | None
    reason_a: str | None = None
    reason_b: str | None = None

    @property
    def difference(self) -> float | None:
        if self.value_a is None or self.value_b is None:
            return None

        return self.value_b - self.value_a


@dataclass(frozen=True)
class ComparisonResult:
    area_a: str
    area_b: str
    unit: str
    sources: tuple[SourceComparison, ...]

    def for_source(self, source: str) -> SourceComparison:
        for comparison in self.sources:
            if comparison.source == source:
                return comparison

        raise KeyError(f"Unknown source: {source}")

    def available_sources(self) -> tuple[str, ...]:
        return tuple(
            comparison.source
            for comparison in self.sources
            if comparison.difference is not None
        )

def _calculate_for_source(
    area: Area,
    counts: Mapping[str, int],
    source: str,
    indicator: Indicator,
) -> tuple[float | None, str | None]:

    if source not in counts:
        return None, "Facility data unavailable for this source."

    value = indicator.calculate(area, counts[source])

    if value is None:
        return None, indicator.unavailable_reason(area)

    return value, None


def compare_areas(
    area_a: Area,
    area_b: Area,
    counts_a: Mapping[str, int],
    counts_b: Mapping[str, int],
    indicator: Indicator,
) -> ComparisonResult:

    source_names = dict.fromkeys((*counts_a, *counts_b))
    comparisons = []

    for source in source_names:
        value_a, reason_a = _calculate_for_source(
            area_a, counts_a, source, indicator
        )

        value_b, reason_b = _calculate_for_source(
            area_b, counts_b, source, indicator
        )

        comparisons.append(
            SourceComparison(
                source=source,
                value_a=value_a,
                value_b=value_b,
                reason_a=reason_a,
                reason_b=reason_b,
            )
        )

    return ComparisonResult(
        area_a=area_a.key,
        area_b=area_b.key,
        unit=indicator.unit(),
        sources=tuple(comparisons),
    )
