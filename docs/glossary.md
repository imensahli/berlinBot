# Glossary — Berlin Dog & Pet-Friendly Neighborhood Guide

BerlinBot uses a shared vocabulary across four bounded contexts — Data Acquisition, Geo Analysis, Visualization and Chat Assistant.

## Shared domain vocabulary

| Term | Meaning |
| :--- | :--- |
| **Dog owner** | A person comparing Berlin neighbourhoods based on the needs of their dog. |
| **Data source** | A category of OpenStreetMap (OSM) features defined by tags in `config.py`. BerlinBot uses dog parks, veterinary clinics and pet shops. |
| **Point of interest (POI)** | An OSM feature represented by an identifier, a facility source and coordinates when available. |
| **Area** | A Berlin postal-code area (PLZ) or district (Bezirk) used to group facilities and calculate indicators. |
| **Spatial join** | A geographic operation that assigns a POI to the area containing its location. |
| **Indicator** | A measure of mapped facilities in an area, expressed as a count, a count per km² or a count per 10,000 residents. |
| **Indicator strategy** | An interchangeable implementation of `Indicator` that defines a calculation and its measurement unit. |
| **Minimum population threshold** | The per-resident indicator requires at least 500 residents. The threshold does not affect counts or density per km². |
| **Data quality report** | A summary of potential issues such as missing names, possible duplicates, points outside Berlin and postcode inconsistencies. |
| **Mapped supply gap** | A low or zero indicator value that may reflect limited supply or incomplete OSM coverage. It cannot establish a real-world shortage on its own. |
| **Source comparison** | The values for one facility source in areas A and B, any reasons for unavailable values and the difference between the two values. |
| **Comparison result** | The area identifiers, shared measurement unit and individual source comparisons returned by `compare_areas()`. |
| **Unavailable value** | An indicator value that cannot be calculated, represented by `None`. A valid zero is represented by `0.0`. |
| **Saturday availability** | A clinic's recorded opening status for a selected Saturday, expressed as `OPEN`, `CLOSED` or `UNKNOWN`. |
| **Saturday availability summary** | The clinics classified as `OPEN` and the separate counts of clinics classified as `CLOSED` or `UNKNOWN`. |
| **Comparison context (planned)** | District statistics from all three facility sources, source dates and quality warnings prepared for the chat assistant. |

## Terminology and UML consistency

The [domain class diagram](class_diagram.png) shows the geographic models, indicator strategies and comparison results. The [Saturday availability diagram](saturday_domain_diagram.png) shows how the domain groups veterinary clinics by status.

### Domain entities and value objects

- `Area` stores the area identifier, size in square kilometres and resident count. `has_valid_population()` checks whether the population is known and meets `MIN_RESIDENTS = 500`.
- `PointOfInterest` stores the OSM identifier, source, latitude and longitude. `has_coordinates()` checks that both coordinates are present, finite and within valid geographic ranges.
- `SourceComparison` stores `value_a` and `value_b` for one source. The optional fields `reason_a` and `reason_b` explain why either value is unavailable. The `difference` property calculates B minus A when both values are available.
- `ComparisonResult` groups the source comparisons for two areas. `for_source()` retrieves a comparison by source key. `available_sources()` returns the keys for which a difference can be calculated.

### Indicator strategies

The abstract class `Indicator` defines two abstract methods and one concrete method.

| Method | Role |
| :--- | :--- |
| `calculate(area, count)` | Abstract method that calculates the selected indicator. |
| `unit()` | Abstract method that returns the measurement unit. |
| `unavailable_reason(area)` | Concrete method that provides a default explanation when an indicator cannot be calculated. |

All three strategies inherit from `Indicator` and implement `calculate()` and `unit()`.

| Strategy | Calculation | Behaviour of `unavailable_reason()` |
| :--- | :--- | :--- |
| `CountIndicator` | Total mapped facility count | Inherits the default implementation. |
| `PerKm2Indicator` | Count divided by area in km² | Overrides the method to explain an invalid area size. |
| `Per10kResidentsIndicator` | Count divided by population, multiplied by 10,000 | Overrides the method to explain missing or insufficient population. |

The Strategy pattern lets `compare_areas()` use the same comparison logic for all three indicators. A new indicator can supply its own calculation and unit without changing the comparison function.

### District comparison

The pure function `compare_areas()` takes two areas, their facility counts and one indicator strategy. Both areas use the same indicator and unit.

BerlinBot uses the source keys `dog_parks`, `veterinary` and `pet_shops`. The domain, application and infrastructure layers must use these keys consistently.

- A source present in either area's count mapping appears in the result. A source absent from both mappings produces no comparison entry.
- A missing source key on one side produces `None` and a reason for that area. An explicit count of zero remains valid when the indicator's other requirements are met.
- A negative facility count is rejected.
- When a calculation succeeds, the corresponding reason field is `None`.
- If either indicator value is unavailable, `difference` is also `None`.

The following test example uses veterinary clinics per 10,000 residents.

| Test area | Clinics | Residents | Indicator value | Explanation |
| :--- | ---: | ---: | :--- | :--- |
| A | 3 | 499 | `None` | `reason_a` explains that the population is below 500. |
| B | 5 | 10,000 | `5.0` | `reason_b` is `None` because the calculation succeeded. |

The difference is unavailable because area A has no valid rate.

### Saturday veterinary availability

The domain summarizes clinics that already have a status. The planned evaluator will apply these rules to OSM `opening_hours` for the selected Saturday.

| Status | Meaning |
| :--- | :--- |
| `OPEN` | The evaluated schedule confirms at least one opening interval on the selected date. |
| `CLOSED` | A valid, fully evaluated schedule confirms that the clinic is closed for the entire selected date. |
| `UNKNOWN` | The schedule is missing, invalid, ambiguous or unsupported, so the opening status cannot be established. |

- `SaturdayStatus` defines the three possible statuses.
- `SaturdayVet` associates a veterinary `PointOfInterest` with a normalized status.
- `SaturdayAvailabilitySummary` stores the open clinics and separate counts of closed clinics and clinics with unknown status.
- `summarize_saturday_availability()` builds the summary from the supplied records.

The application layer will pass the selected date to the infrastructure adapter, which will parse and evaluate the schedule. Recorded opening hours do not guarantee that a clinic is open or has an appointment available.

### Domain model decisions

- Population is an attribute of `Area`. The model uses no separate `Residents` or `AreaStatistic` class.
- Facility counts are supplied separately so the same `Area` can be used across multiple sources.
- Geo Analysis domain rules are independent of Streamlit, GeoPandas, Folium, OSMnx, external APIs and `config.py`.

## Implementation status

**Implemented and tested in the domain**

- Area and POI models, coordinate validation and the minimum population rule.
- Three indicator strategies and validation of facility counts and area sizes.
- Two-area comparison across multiple sources, including per-area explanations for unavailable values.
- Saturday status representation and aggregation of clinics with known or unknown status.

The local test run at commit `4da3442` completed with **38 passing tests**. The [README testing section](../README.md#6-automated-testing) records the test coverage and TDD commits.

**Integration in progress**

- Priority 1 — connect the district comparison to the application use case, data repositories and Streamlit interface.
- Priority 2 — evaluate raw OSM schedules for a selected Saturday and connect the results to the veterinary filter.

**Planned**

- Priority 3 — extend the chat assistant from the currently selected source to a comparison context covering all three facility sources.