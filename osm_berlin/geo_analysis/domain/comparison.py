
from collections.abc import Mapping
from dataclasses import dataclass

from osm_berlin.geo_analysis.domain.area import Area
from osm_berlin.geo_analysis.domain.indicators import Indicator


@dataclass(frozen=True)
class SourceComparison:
    source: str
    value_a: float | None
    value_b: float | None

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
        value_a = (
            indicator.calculate(area_a, counts_a[source])
            if source in counts_a
            else None
        )

        value_b = (
            indicator.calculate(area_b, counts_b[source])
            if source in counts_b
            else None
        )

        comparisons.append(
            SourceComparison(
                source=source,
                value_a=value_a,
                value_b=value_b,
            )
        )

    return ComparisonResult(
        area_a=area_a.key,
        area_b=area_b.key,
        unit=indicator.unit(),
        sources=tuple(comparisons),
    )
