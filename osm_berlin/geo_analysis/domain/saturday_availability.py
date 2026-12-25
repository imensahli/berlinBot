
from dataclasses import dataclass
from enum import Enum
from collections.abc import Iterable

from osm_berlin.geo_analysis.domain.point_of_interest import (
    PointOfInterest,
)


class SaturdayStatus(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class SaturdayVet:
    poi: PointOfInterest
    status: SaturdayStatus


@dataclass(frozen=True)
class SaturdayAvailabilitySummary:
    open_vets: tuple[PointOfInterest, ...]
    closed_count: int
    unknown_count: int


def summarize_saturday_availability(
    vets: Iterable[SaturdayVet],
) -> SaturdayAvailabilitySummary:

    open_vets = []
    closed_count = 0
    unknown_count = 0

    for vet in vets:
        if vet.status == SaturdayStatus.OPEN:
            open_vets.append(vet.poi)

        elif vet.status == SaturdayStatus.CLOSED:
            closed_count += 1

        else:
            unknown_count += 1

    return SaturdayAvailabilitySummary(
        open_vets=tuple(open_vets),
        closed_count=closed_count,
        unknown_count=unknown_count,
    )
