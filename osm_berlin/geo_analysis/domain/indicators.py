
from abc import ABC, abstractmethod

from osm_berlin.geo_analysis.domain.area import Area


class Indicator(ABC):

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


class Per10kResidentsIndicator(Indicator):

    def calculate(
        self,
        area: Area,
        count: int,
    ) -> float | None:

        if not area.has_valid_population():
            return None

        residents = area.residents
        assert residents is not None

        return (count / residents) * 10_000

    def unit(self) -> str:
        return "per 10,000 residents"
