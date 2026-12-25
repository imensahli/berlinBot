# Glossary — Berlin Dog & Pet-Friendly Neighborhood Guide

The following terms define the shared domain vocabulary used across BerlinBot's four bounded contexts. Planned concepts are explicitly identified.

| Term | Meaning |
| :--- | :--- |
| **Data source** | One configured category of OpenStreetMap (OSM) objects, such as dog parks, veterinary clinics or pet shops, defined using OSM tags in `config.py`. |
| **Point of interest (POI)** | An OSM feature represented as a point with an identifier, geographic coordinates and available attributes. |
| **Area** | A Berlin postal-code area (PLZ) or district (Bezirk) used for assigning facilities and calculating indicators. |
| **Spatial join** | A geographic operation that assigns a POI to the area containing its location. |
| **Indicator** | A calculation rule for measuring mapped facilities in an Area: total count, count per km² or count per 10,000 residents. |
| **Data quality report** | A report identifying potential data problems, including missing names, duplicates, points outside Berlin and postal-code inconsistencies. |
| **Mapped supply gap** | An area with low or zero mapped facility availability according to a selected indicator. This may reflect limited supply or incomplete OSM coverage and does not prove a real-world shortage. |
| **Comparison result (planned)** | The calculated indicator values for two selected Berlin districts across dog parks, veterinary clinics and pet shops, including their differences and unavailable values. |
| **Saturday availability (planned)** | A veterinary clinic's recorded opening-hours status for a selected Saturday date, classified as OPEN, CLOSED or UNKNOWN. Missing, invalid or unsupported schedules are treated as UNKNOWN. |
| **Comparison context (planned)** | Structured district statistics from all three facility sources, including source dates and quality warnings, prepared for the chatbot to explain. |

## Terminology and UML consistency

The proposed UML class diagram uses the following domain concepts:

- `Area` — represents an Area.
- `PointOfInterest` — represents a Point of interest.
- `Indicator` — defines the calculation interface for indicators.
- `ComparisonResult` — represents a Comparison result.

`CountIndicator`, `PerKm2Indicator` and `Per10kResidentsIndicator` are specialized implementations of `Indicator`.

Population is represented as an attribute of `Area`; a separate `Residents` class is not required in the proposed model. `AreaStatistic` is not retained as a separate domain class.

## Implementation status

The existing BerlinBot application primarily uses GeoDataFrames and Python functions for geographic analysis.

Comparison results, Saturday availability classification and three-source comparison context describe planned enhancements. Their inclusion in the glossary does not imply that these functionalities have already been implemented.