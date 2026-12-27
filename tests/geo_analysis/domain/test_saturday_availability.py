
from osm_berlin.geo_analysis.domain.point_of_interest import (
    PointOfInterest,
)
from osm_berlin.geo_analysis.domain.saturday_availability import (
    SaturdayStatus,
    SaturdayVet,
    summarize_saturday_availability,
)


def make_vet(osm_id: str) -> PointOfInterest:
    return PointOfInterest(
        osm_id=osm_id,
        source="veterinary",
        lat=52.52,
        lon=13.40,
    )


def test_saturday_availability_summary():
    vets = [
        SaturdayVet(make_vet("1"), SaturdayStatus.OPEN),
        SaturdayVet(make_vet("2"), SaturdayStatus.CLOSED),
        SaturdayVet(make_vet("3"), SaturdayStatus.UNKNOWN),
    ]

    result = summarize_saturday_availability(vets)

    assert len(result.open_vets) == 1
    assert result.open_vets[0].osm_id == "1"
    assert result.closed_count == 1
    assert result.unknown_count == 1


def test_unknown_is_not_treated_as_open():
    vets = [
        SaturdayVet(make_vet("1"), SaturdayStatus.UNKNOWN),
    ]

    result = summarize_saturday_availability(vets)

    assert result.open_vets == ()
    assert result.closed_count == 0
    assert result.unknown_count == 1


def test_empty_veterinary_list():
    result = summarize_saturday_availability([])

    assert result.open_vets == ()
    assert result.closed_count == 0
    assert result.unknown_count == 0
