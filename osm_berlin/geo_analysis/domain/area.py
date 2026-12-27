
from dataclasses import dataclass

MIN_RESIDENTS = 500


@dataclass(frozen=True)
class Area:
    key: str
    area_km2: float
    residents: int | None

    def has_valid_population(self) -> bool:
        return (
            self.residents is not None
            and self.residents >= MIN_RESIDENTS
        )
