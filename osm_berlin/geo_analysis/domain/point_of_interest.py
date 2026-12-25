from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class PointOfInterest:
    osm_id: str
    source: str
    lat: float | None
    lon: float | None

    def has_coordinates(self) -> bool:
        if self.lat is None or self.lon is None:
            return False

        return (
            isfinite(self.lat)
            and isfinite(self.lon)
            and -90 <= self.lat <= 90
            and -180 <= self.lon <= 180
        )