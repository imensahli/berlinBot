# Step 2 — Development Priorities and User Stories

| Project Information | Details |
|---|---|
| Project | Berlin Dog & Pet-Friendly Neighborhood Guide |
| Application | BerlinBot |
| Repository | [imensahli/berlinBot](https://github.com/imensahli/berlinBot) |
| Course | Advanced Software Engineering, Part II |
| University | Berliner Hochschule für Technik (BHT) |

## Overview

BerlinBot supports dog owners in exploring and comparing pet-related facilities across Berlin. The application uses OpenStreetMap (OSM) data to provide geographic visualizations, area-based indicators and contextual assistance.

Based on the findings from the Event Storming workshop, the existing application and the identified user needs, three features were selected for further development.

1. District comparison across three facility sources.
2. Saturday veterinary availability.
3. Chat assistance across three facility sources.

The selected features address limitations in the existing application while supporting the gradual introduction of Domain-Driven Design (DDD), Clean Architecture and Test-Driven Development (TDD).

The original prioritization was established during Exercise 1. The implementation scope and progress have been updated to reflect Exercise 2.

## 1. Candidate Functionalities

The following candidates were identified through the Event Storming workshop, the exercise recommendations and an analysis of the existing application.

| # | Candidate functionality | Origin |
|---|---|---|
| 1 | Compare two Berlin districts (Bezirke) side by side | Event Storming, exercise sheet |
| 2 | Filter veterinary clinics by Saturday availability | Event Storming |
| 3 | Extend the chat assistant to all three facility sources | Event Storming, exercise sheet |
| 4 | Expand automated tests for core functions | Event Storming, exercise sheet |
| 5 | Display dog parks using their geographic boundaries | Event Storming |
| 6 | Calculate a combined pet-friendliness score | Team proposal |
| 7 | Improve missing facility names | Team proposal |

Related documentation:

- [Event Storming and Context Map](event_storming.md)
- [Event Storming Board](event_storming.png)
- [Bounded Context Map](context_map.png)
- [Domain Glossary](glossary.md)

## 2. Value and Effort Assessment

Each candidate was assessed according to its expected user value, implementation effort, technical dependencies and data limitations.

### Assessment criteria

- **Value** represents the expected benefit for dog owners and the contribution to the application's primary use case.
- **Effort** represents the estimated development, integration and testing work required to deliver the feature.
- **Technical risk** includes dependencies on external services, incomplete OSM data, architectural changes and additional business rules.

The following assessment records the findings from the initial application review.

| # | Candidate functionality | Value | Effort | Findings and justification |
|---|---|---|---|---|
| 1 | Compare two districts side by side | HIGH | MEDIUM | The existing application supports area and indicator selection. A direct comparison between two districts across all three facility sources requires additional orchestration and presentation logic. Existing geographic calculations can be reused. |
| 2 | Saturday veterinary availability | HIGH | HIGH | The existing filter exposes raw OSM opening-hours fragments. Reliable filtering requires schedule parsing, date-specific evaluation, exception handling and explicit treatment of missing or unsupported values. |
| 3 | Three-source chat assistant | HIGH | HIGH | The existing assistant receives information from one selected source. Combined advice requires multi-source aggregation, structured context preparation and validation of generated answers. |
| 4 | Expand automated tests | HIGH | MEDIUM | The original Part I application had no automated tests. Exercise 1 introduced four category-filtering tests. Further testing is required as additional domain rules and architectural layers are introduced. |
| 5 | Display dog park boundaries | MEDIUM | HIGH | The existing acquisition process converts geographic objects into points. Preserving polygon boundaries requires changes to data acquisition, storage and map rendering. |
| 6 | Combined pet-friendliness score | HIGH | HIGH | A combined score requires all three sources, normalization rules and a justified weighting method. Different user preferences may produce different rankings. |
| 7 | Improve missing facility names | MEDIUM | MEDIUM | The reviewed dataset contained 32 unnamed dog parks out of 73. Missing OSM attributes limit the extent to which reliable names can be recovered. |

## 3. Selected Priorities

The team selected three user-facing features that directly support the relocation and facility-discovery needs of dog owners.

| Priority | Selected functionality | Value | Effort | Exercise 2 scope |
|---|---|---|---|---|
| 1 | District comparison | HIGH | MEDIUM | Primary feature |
| 2 | Saturday veterinary availability | HIGH | HIGH | Second feature |
| 3 | Three-source chat assistant | HIGH | HIGH | Future extension |

District comparison provides the foundation for reusable geographic analysis across multiple facility sources.

Saturday veterinary availability introduces an additional business requirement involving schedule interpretation, uncertainty handling and data-quality limitations.

The three-source chatbot depends on reliable comparison results and structured information from the preceding features.

### Candidates not selected as separate priorities

| # | Candidate | Decision and justification |
|---|---|---|
| 4 | Expand automated tests | Integrated into the development process through TDD. Automated testing is a cross-cutting quality requirement for all selected features. |
| 5 | Display dog park boundaries | Deferred because it requires substantial changes to the acquisition and visualization pipelines. |
| 6 | Combined pet-friendliness score | Deferred until a transparent and justified weighting method can be established. |
| 7 | Improve missing facility names | Deferred because missing OSM attributes cannot always be recovered reliably without additional data sources. |

## 4. User Stories and Acceptance Criteria

### Priority 1 — District Comparison

**User story**

As a dog owner, I want to compare two Berlin districts (Bezirke) side by side using indicators for dog parks, veterinary clinics and pet shops, so that I can choose a district that better suits my dog's needs.

**Justification**

The existing dashboard allows users to explore individual facility sources and geographic indicators. A side-by-side comparison reduces the need to switch between different dashboard configurations and manually compare results.

The feature supports relocation decisions by presenting consistent and explainable measurements for both districts.

**Business rules and acceptance criteria**

- The user selects two different Berlin districts.
- Both selected districts must be valid and available in the repository.
- Selecting the same district twice or an unknown district produces an explicit validation response.
- The comparison considers all three facility sources.
- Both districts use the same selected indicator and measurement unit.
- Results are presented separately for each facility source.
- Missing measurements remain distinguishable from valid zero values.
- Unavailable measurements include an explanation where applicable.
- Differences are calculated as District B minus District A.
- A difference is unavailable when either corresponding measurement is unavailable.
- Relevant source dates and OSM data-quality limitations are communicated to the user.

#### Supported facility sources

| Facility source | Source identifier |
|---|---|
| Dog parks | `dog_parks` |
| Veterinary clinics | `veterinary` |
| Pet shops | `pet_shops` |

#### Supported indicators

| Indicator | Domain strategy | Calculation |
|---|---|---|
| Total count | `CountIndicator` | Number of mapped facilities |
| Facilities per km² | `PerKm2Indicator` | Facility count divided by area in km² |
| Facilities per 10,000 residents | `Per10kResidentsIndicator` | Facility count divided by population and multiplied by 10,000 |

#### Validation and unavailable values

| Condition | Expected behaviour |
|---|---|
| Valid facility count of zero | Return `0.0` when the selected indicator can be calculated. |
| Missing facility source for one district | Return `None` for the affected district and provide an explanation. |
| Missing facility source for both districts | Report the unavailable source through application-level quality information. |
| Negative facility count | Reject the invalid input. |
| Missing population | Return `None` for the population-based indicator and provide an explanation. |
| Population below 500 residents | Return `None` for the population-based indicator and provide an explanation. |
| Population of exactly 500 residents | Allow the population-based calculation. |
| Invalid area size | Return `None` for the area-based indicator and provide an explanation. |
| Unavailable measurement in either district | Return `None` for the corresponding difference. |

The minimum population requirement is defined centrally in the Domain Layer using `MIN_RESIDENTS = 500`.

#### Example acceptance scenario

The following example uses synthetic test data.

| Measurement | District A | District B |
|---|---:|---:|
| Veterinary clinics | 3 | 5 |
| Residents | 499 | 10,000 |
| Clinics per 10,000 residents | Unavailable | 5.0 |

The population-based indicator for District A is unavailable because its population is below the minimum threshold.

The comparison preserves the valid facility count and provides an explanation for the unavailable indicator. The difference between the two population-based indicators is also unavailable.

**Implementation status**

The domain calculation and comparison logic have been implemented and tested.

The implementation includes:

- `Area`
- `Indicator`
- `CountIndicator`
- `PerKm2Indicator`
- `Per10kResidentsIndicator`
- `SourceComparison`
- `ComparisonResult`
- `compare_areas()`

The Strategy design pattern allows indicator calculations to be selected independently of the comparison logic.

The `reason_a` and `reason_b` fields provide explanations for unavailable measurements. Indicator-specific explanations are supplied through `unavailable_reason()`.

Application-layer orchestration, repository integration, quality-information handling and the Streamlit comparison interface remain in development.

**Estimated effort:** MEDIUM

**Related diagrams**

- [Domain Class Diagram](class_diagram.png)
- [District Comparison Sequence Diagram](sequence.png)

---

### Priority 2 — Saturday Veterinary Availability

**User story**

As a dog owner, I want to filter veterinary clinics by their recorded opening hours for a selected Saturday, so that I can identify clinics that may be available on that date.

**Justification**

The existing application exposes raw OSM opening-hours expressions. Users must interpret these expressions manually, which makes it difficult to identify suitable veterinary clinics.

A dedicated Saturday filter provides a more accessible interpretation of recorded opening hours while communicating uncertainty in incomplete or unsupported schedules.

**Business rules and acceptance criteria**

- The user selects a specific Saturday date.
- The application validates that the selected date is a Saturday.
- Only veterinary facilities are included in the availability evaluation.
- Raw OSM `opening_hours` expressions are evaluated using a suitable schedule parser.
- Schedule evaluation considers the selected date and applicable exceptions.
- Availability is classified as `OPEN`, `CLOSED` or `UNKNOWN`.
- Missing, invalid, ambiguous or unsupported schedules produce `UNKNOWN`.
- Clinics with unknown availability remain distinguishable from confirmed closures.
- The results include clinics classified as open and separate counts of closed clinics and clinics with unknown availability.
- Empty datasets return an empty availability summary.
- Recorded opening hours do not guarantee actual opening conditions or appointment availability.

#### Availability classification

| Status | Business rule |
|---|---|
| `OPEN` | The evaluated schedule confirms at least one opening interval on the selected Saturday. |
| `CLOSED` | A valid, fully evaluated schedule confirms that the clinic is closed for the entire selected Saturday. |
| `UNKNOWN` | The schedule is missing, invalid, ambiguous or unsupported, preventing a reliable classification. |

#### Example schedule evaluations

The following examples illustrate expected behaviour for an ordinary Saturday without additional date-specific exceptions.

| OSM `opening_hours` expression | Expected status | Explanation |
|---|---|---|
| `Sa 10:00-12:00` | `OPEN` | An explicit Saturday opening interval exists. |
| `Mo-Sa 09:00-18:00` | `OPEN` | Saturday is included in the specified weekday range. |
| `24/7` | `OPEN` | The recorded schedule indicates continuous operation. |
| `Mo-Fr 09:00-18:00` | `CLOSED` | The valid schedule contains no Saturday opening interval. |
| `Sa off` | `CLOSED` | Saturday is explicitly marked as closed. |
| Missing value | `UNKNOWN` | No opening-hours information is available. |
| Invalid or unsupported expression | `UNKNOWN` | The schedule cannot be evaluated reliably. |

These examples define expected behaviour for the planned schedule adapter. They do not represent completed parser integration tests.

#### Architectural responsibilities

| Layer | Responsibility |
|---|---|
| Domain | Represent normalized availability statuses and summarize veterinary availability records. |
| Application | Validate the selected Saturday, coordinate repository access and request schedule evaluation through a port. |
| Infrastructure | Read veterinary data and interpret raw OSM `opening_hours` expressions using a schedule parser. |
| Interface | Collect the selected date and display open clinics, availability summaries and relevant warnings. |

**Implementation status**

The domain representation and aggregation of Saturday veterinary availability have been implemented and tested.

The implementation includes:

- `SaturdayStatus`
- `SaturdayVet`
- `SaturdayAvailabilitySummary`
- `summarize_saturday_availability()`

The Domain Layer processes normalized availability statuses. Raw schedule parsing, selected-date evaluation, application orchestration and Streamlit integration remain in development.

The initial end-to-end implementation will focus on supported schedules and explicit handling of uncertain results. Remaining schedule cases will be documented as follow-up GitHub issues.

**Estimated effort:** HIGH

**Effort rationale**

Reliable evaluation requires support for OSM schedule syntax, weekday ranges, date-specific exceptions, incomplete information and automated verification across multiple architectural layers.

**Related diagram**

- [Saturday Availability Domain Diagram](saturday_domain_diagram.png)

---

### Priority 3 — Chat Assistant Using All Three Data Sources

**User story**

As a dog owner, I want the chat assistant to consider dog parks, veterinary clinics and pet shops together, so that I can receive a more complete explanation of which Berlin district suits my needs.

**Justification**

The existing assistant receives information from the currently selected dashboard source. Users must switch between facility categories to obtain information about other sources.

Combining structured results from all three facility sources would allow the assistant to explain district-level differences within a single conversation.

**Business rules and acceptance criteria**

- The application obtains statistics from all three stored facility sources independently of the currently selected dashboard source.
- Geo Analysis calculates the district indicators before information is supplied to the language model.
- Both districts use consistent indicators and measurement units.
- A Context Builder prepares structured comparison results, source dates and quality warnings.
- The assistant explains the supplied calculations and available evidence.
- Facility counts and indicator values originate from deterministic application calculations.
- Missing measurements and their corresponding explanations are preserved.
- The assistant communicates limitations in OSM coverage and data quality.
- The assistant must not invent facility counts, opening hours or availability.
- Recommendations reflect the available indicators and explicitly stated user preferences.
- A district must not be presented as universally superior without a defined ranking method or relevant user criteria.

#### Example user question

> How do Mitte and Pankow compare in terms of dog parks, veterinary clinics and pet shops per 10,000 residents?

#### Expected response behaviour

The assistant should:

1. Use the calculated comparison results for both districts.
2. Explain differences for each facility source.
3. Identify unavailable measurements and their causes.
4. Communicate relevant data-quality limitations.
5. Explain the trade-offs without introducing unsupported numerical claims.

#### Separation of responsibilities

| Component | Responsibility |
|---|---|
| Geo Analysis | Calculate indicators, differences and explanations for unavailable measurements. |
| Application Layer | Coordinate data access and prepare validated comparison results. |
| Context Builder | Assemble structured statistics, source dates and quality information. |
| LLM Client | Provide access to the language-model service through an application port. |
| Chat Assistant | Generate natural-language explanations grounded in the supplied information. |

**Implementation status**

The three-source chatbot remains a planned extension.

The existing assistant processes information from the currently selected dashboard source.

As part of Exercise 2, access to the existing language-model service will be separated through an `LLMClient` port. A fake implementation will support automated testing without external API calls.

The future three-source extension will reuse the district comparison results developed for Priority 1.

**Estimated effort:** HIGH

**Effort rationale**

The feature requires multi-source data orchestration, consistent indicator calculations, structured context preparation, provider integration and validation of generated answers.

## 5. Implementation Order and Exercise 2 Scope

The implementation order has been revised to reflect the Exercise 2 requirements and the technical dependencies between features.

The team will develop the first two priorities incrementally across the architectural layers. The three-source chatbot remains a subsequent extension.

### Phase 1 — District Comparison

**Priority 1**

Establish a reusable comparison workflow across the three facility sources.

Completed domain work:

- Geographic area and point-of-interest models.
- Interchangeable indicator strategies.
- Minimum population validation.
- Comparison across multiple facility sources.
- Handling of missing measurements and valid zero values.
- Explanations for unavailable indicator values.
- Domain unit tests.

Remaining implementation:

- Define application request and result objects.
- Define repository ports using `typing.Protocol`.
- Implement the district comparison use case.
- Connect the GeoPandas repository adapter.
- Integrate the comparison workflow into Streamlit.
- Display comparison results and quality information.
- Complete application and integration tests.

### Phase 2 — Saturday Veterinary Availability

**Priority 2**

Deliver a working Saturday veterinary filter across the Domain, Application, Infrastructure and Interface layers.

Completed domain work:

- Availability status enumeration.
- Veterinary availability representation.
- Aggregation of open, closed and unknown records.
- Domain tests for normalized statuses and empty datasets.

Remaining implementation:

- Validate the selected Saturday date.
- Define an application port for schedule evaluation.
- Implement an infrastructure adapter for OSM opening-hours interpretation.
- Handle missing, invalid and unsupported schedules.
- Connect the Saturday availability use case to Streamlit.
- Display filtered clinics and availability summaries.
- Complete application and integration tests.
- Record deferred schedule cases as GitHub issues.

### Phase 3 — Three-Source Chat Assistant

**Priority 3**

Extend the assistant after the district comparison workflow and its supporting data contracts are established.

Planned implementation:

- Reuse the calculated district comparison results.
- Prepare structured context across all three facility sources.
- Include source dates, quality warnings and unavailable-value explanations.
- Generate evidence-based natural-language comparisons.
- Validate assistant responses against calculated results.

The architectural refactoring of the existing selected-source assistant is included in Exercise 2 independently of this future feature.

## 6. Software Engineering and Quality Assurance

The selected features are developed incrementally using the following software engineering principles.

| Principle | Application within BerlinBot |
|---|---|
| Domain-Driven Design | Maintain the four established bounded contexts and use consistent domain terminology. |
| Clean Architecture | Separate business rules, application orchestration, external data processing and presentation. |
| Encapsulation | Keep validation and calculation behaviour within the relevant domain models. |
| Abstraction | Define a common `Indicator` abstraction and application ports for external dependencies. |
| Inheritance | Implement specialized indicator strategies through the abstract `Indicator` class. |
| Polymorphism | Execute different indicator calculations through the same calculation interface. |
| Composition | Combine geographic areas, indicator strategies and source comparisons to produce comparison results. |
| Strategy pattern | Select interchangeable indicator calculations without modifying the comparison function. |
| Dependency inversion | Define application ports and inject concrete infrastructure adapters. |
| Test-Driven Development | Specify expected behaviour through failing tests before implementing domain functionality. |

### Verified domain test results

The local test run at commit `4da3442` completed with 38 passing tests.

| Test module | Test cases |
|---|---:|
| `test_filters.py` | 4 |
| `test_indicators.py` | 15 |
| `test_point_of_interest.py` | 9 |
| `test_comparison.py` | 7 |
| `test_saturday_availability.py` | 3 |
| **Total** | **38** |

The passing tests verify the implemented domain behaviour. Application-layer tests, infrastructure integration tests and automated architectural dependency checks remain part of the wider Exercise 2 implementation.

Detailed testing instructions and Red–Green commit history are documented in the [README](../README.md#6-automated-testing).

## 7. Implementation Status Summary

The following table distinguishes implemented domain functionality from the remaining end-to-end integration work.

| Feature | Domain implementation | Application and infrastructure | Streamlit integration |
|---|---|---|---|
| District comparison | Implemented and tested | In development | Pending |
| Saturday veterinary availability | Status models and aggregation implemented and tested | In development | Pending |
| Three-source chat assistant | Planned extension using existing comparison results | Planned | Planned |

A feature is considered complete when its business rules, application workflow, infrastructure adapters and user interface are connected and the relevant automated tests pass.

## 8. Related Architecture and Project Documentation

| Document | Reference |
|---|---|
| Project overview and testing instructions | [README](../README.md) |
| Event Storming and Context Map | [Event Storming](event_storming.md) |
| Bounded Context Map | [Context Map](context_map.png) |
| Domain terminology | [Glossary](glossary.md) |
| Architecture layer mapping | [Layer Map](layers.md) |
| Use Case Diagram | [Use Case Diagram](use_case.png) |
| Domain Class Diagram | [Class Diagram](class_diagram.png) |
| District Comparison Sequence Diagram | [Sequence Diagram](sequence.png) |
| Clean Architecture Package Diagram | [Package Diagram](package_diagram.png) |
| Saturday Availability Domain Diagram | [Saturday Domain Diagram](saturday_domain_diagram.png) |
| Automated test evidence | [Pytest Results](pytest.png) |