# 🐕 Berlin Dog & Pet-Friendly Neighborhood Guide

An interactive **Streamlit & OpenStreetMap (OSM) geovisualization application** designed to help dog owners in Berlin explore and compare pet-related facilities across postal-code areas (PLZ) and administrative districts (Bezirk).

The project focuses on three types of facilities:

- **Dog parks:** `leisure=dog_park`
- **Veterinary clinics:** `amenity=veterinary`
- **Pet shops:** `shop=pet`

The application combines geographic analysis, interactive maps, demographic indicators, data quality assessment, and an AI-powered chatbot.

**Live Application:** [Open Streamlit Dashboard](https://berlinbot-fw7vpvj2fryhv7kzhpilys.streamlit.app/)

**Project Documentation:** [View Documentation (PDF)](documentation.pdf)

## 1. Features

- **Interactive Maps:** Choropleth, Heatmap, and Point Cluster visualizations using Folium and GeoPandas.
- **Geographic Analysis:** Explore facilities across Berlin postal-code areas and districts.
- **Demographic Indicators:** Compare facility counts, density per km², and availability per 10,000 residents.
- **Category Filtering:** Filter OpenStreetMap locations by selected categories.
- **Data Quality Assessment:** Identify missing names, potential duplicates, invalid coordinates, and postal-code inconsistencies.
- **AI Chat Assistant:** Uses OpenAI GPT-4o mini (`gpt-4o-mini`) to answer questions based on the dashboard's aggregated statistics and data quality information.
- **Data Export:** Download aggregated analysis results as CSV files.

## 2. Technologies

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web interface |
| GeoPandas | Geographic processing and spatial joins |
| Pandas | Data manipulation and aggregation |
| OSMnx | OpenStreetMap data acquisition |
| Folium | Interactive geographic visualization |
| Streamlit-Folium | Displaying Folium maps in Streamlit |
| Pytest | Automated unit testing |
| OpenAI GPT-4o mini | AI-powered chatbot |
| Git & GitHub | Version control and collaboration |

## 3. Installation and Setup

### Clone the Repository

```bash
git clone https://github.com/imensahli/berlinBot.git
cd berlinBot
```

### Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows:

```powershell
.venv\Scripts\activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Download OSM Data

If the required OSM CSV files are not already present in `datasets/`, run:

```bash
python download_osm.py
```

OSM data is downloaded separately and saved locally. The Streamlit application reads the stored files instead of repeatedly making Overpass API requests.

### Configure the OpenAI Chatbot

The chatbot uses the **OpenAI GPT-4o mini** model.

Create a file named `.streamlit/secrets.toml` in the project root and add:

```toml
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"
```

The API key name must match the configuration used by `core/chat.py`.

Chatbot configuration:

- Provider: OpenAI
- Model: `gpt-4o-mini`
- API Base URL: `https://api.openai.com/v1`

**Security:** Never commit your API key or `secrets.toml` to GitHub. Include `.streamlit/secrets.toml` in `.gitignore`.

For Streamlit Community Cloud, configure the API key separately in the deployed application's Secrets settings.

### Run the Streamlit Application

```bash
python -m streamlit run main.py
```

The application will be available locally at:

http://localhost:8501

## 4. Domain-Driven Design (DDD)

As part of **Advanced Software Engineering Part II**, the application introduces a Domain-Driven Design structure to improve maintainability, modularity, separation of responsibilities, and automated testing.

### Bounded Contexts

Based on the team's Event Storming board, the application is organized into four bounded contexts:

| Bounded Context | Responsibility |
|---|---|
| Data Acquisition | Download OpenStreetMap data, convert geometries into points, and save data locally. |
| Geo Analysis | Perform spatial joins, category filtering, indicator calculations, and data quality checks. |
| Visualization | Display interactive maps, filters, key figures, and downloadable results. |
| Chat Assistant | Handle natural-language questions and generate explanations using aggregated dashboard data. |

Each bounded context has its own package under `osm_berlin/`.

This structure provides a foundation for extending the application without mixing domain logic with interface code or external services.

### Project Structure

```text
berlinBot/
├── main.py
├── config.py
├── download_osm.py
│
├── core/
│   ├── methods.py
│   ├── chat.py
│   └── HelperTools.py
│
├── osm_berlin/
│   ├── __init__.py
│   │
│   ├── data_acquisition/
│   │   ├── __init__.py
│   │   └── domain/
│   │       └── __init__.py
│   │
│   ├── geo_analysis/
│   │   ├── __init__.py
│   │   └── domain/
│   │       ├── __init__.py
│   │       ├── area.py
│   │       ├── point_of_interest.py
│   │       ├── indicators.py
│   │       ├── comparison.py
│   │       ├── saturday_availability.py
│   │       └── filters.py
│   │
│   ├── visualization/
│   │   ├── __init__.py
│   │   └── domain/
│   │       └── __init__.py
│   │
│   └── chat_assistant/
│       ├── __init__.py
│       └── domain/
│           └── __init__.py
│
├── tests/
│   └── geo_analysis/
│       └── domain/
│           ├── test_filters.py
│           ├── test_indicators.py
│           ├── test_point_of_interest.py
│           ├── test_comparison.py
│           └── test_saturday_availability.py
│
├── docs/
├── datasets/
├── requirements.txt
└── README.md
```

The existing `core/` modules remain in place to preserve the functionality of the current Streamlit application during the architectural refactoring.

The `geo_analysis/domain/` package now contains implemented domain entities, indicator strategies, district comparison logic, and Saturday veterinary availability rules. These components are independent of Streamlit, GeoPandas, and external services.

The Application and Infrastructure layers will connect the implemented domain logic to the data repositories and user interface as part of Exercise 2.

### Architecture Diagrams and Exercise Documentation

The following documents describe our Event Storming, bounded contexts, UML models, and selected development priorities.

| Document | Link |
|---|---|
| Event Storming and Context Map | [Step 1 Documentation](docs/event_storming.md) |
| Bounded Context Map | [Context Map](docs/context_map.png) |
| Domain Glossary | [Glossary](docs/glossary.md) |
| Priorities and User Stories | [Step 2 Documentation](docs/priorities_and_user_stories.md) |
| Use Case Diagram | [Use Case Diagram](docs/use_case.png) |
| Domain Class Diagram | [Class Diagram](docs/class_diagram.png) |
| District Comparison Sequence Diagram (Target Architecture) | [Sequence Diagram](docs/sequence.png) |
| Layer Responsibility Mapping | [Layer Map](docs/layers.md) |
| Clean Architecture Package Diagram | [Package Diagram](docs/package_diagram.png) |
| Saturday Availability Domain Diagram | [Saturday Domain Diagram](docs/saturday_domain_diagram.png) |
| DDD Folder Structure | [Folder Structure](docs/DDD_folder_structure.png) |
| Automated Test Evidence | [Pytest Screenshot](docs/pytest.png) |

The UML class diagrams reflect the implemented Geo Analysis domain models, including indicator strategies, district comparison, and Saturday veterinary availability.

The sequence and package diagrams describe the target Clean Architecture structure for Exercise 2. The domain calculations and Saturday availability rules have been implemented and tested, while the Application Layer, Infrastructure adapters, and Streamlit integration are being developed.

The three-source chatbot extension remains a planned feature.

## 5. Domain Logic Refactoring

As the first DDD refactoring step, two functions were extracted from `core/methods.py` into:

`osm_berlin/geo_analysis/domain/filters.py`

### `_split_values(series)`

Splits semicolon-separated OpenStreetMap attributes into individual category values.

Example:

```python
"italian;pizza"
```

Becomes:

```python
["italian", "pizza"]
```

This allows locations containing multiple category values to be filtered correctly.

### `filter_category(gdf, col, category)`

Filters OpenStreetMap records according to the user's selected category.

The function supports:

- Filtering by an individual category.
- Handling multiple values in one attribute.
- Returning all locations when `All` is selected.
- Handling missing category columns without raising an exception.

These functions are independent of Streamlit, file operations, external APIs, and map rendering.

The existing `core/methods.py` imports them from the new domain package, allowing the original application interface to remain unchanged.

### Exercise 2 — Domain Layer Implementation

The Geo Analysis domain has been extended with domain entities, indicator strategies, district comparison logic, and Saturday veterinary availability rules.

**Domain Classes**

| Module | Classes / Functions | Responsibility |
|---|---|---|
| `area.py` | `Area` | Represents a geographic area and validates the minimum population requirement. |
| `point_of_interest.py` | `PointOfInterest` | Represents an OSM facility and validates geographic coordinates. |
| `indicators.py` | `Indicator`, `CountIndicator`, `PerKm2Indicator`, `Per10kResidentsIndicator` | Implements three interchangeable facility indicators. |
| `comparison.py` | `SourceComparison`, `ComparisonResult`, `compare_areas()` | Compares two geographic areas across multiple facility sources. |
| `saturday_availability.py` | `SaturdayStatus`, `SaturdayVet`, `SaturdayAvailabilitySummary`, `summarize_saturday_availability()` | Summarizes veterinary clinics by normalized Saturday availability. |

### Domain Business Rules

The following rules are implemented and covered by unit tests:

- **Minimum population:** The minimum population threshold is defined as `MIN_RESIDENTS = 500`. Population-based indicators return `None` when the population is missing or below this threshold.
- **Invalid facility counts:** Negative facility counts raise a `ValueError`.
- **Invalid area size:** Density calculations return `None` when `area_km2` is zero, negative, or non-finite.
- **Missing versus zero:** A valid zero count produces `0.0`, whereas missing source data produces `None`.
- **District comparison:** Differences are calculated as District B minus District A. A difference is unavailable when either value cannot be calculated.
- **Saturday availability:** Veterinary clinics are classified using `OPEN`, `CLOSED`, and `UNKNOWN`. Unknown availability is not treated as confirmed closure.

### Handling Unavailable Comparison Values

The domain distinguishes between unavailable measurements and valid zero values.

- `None` represents an unavailable measurement.
- `0.0` represents a valid calculated value of zero.
- `reason_a` and `reason_b` explain why an indicator could not be calculated for the corresponding area.

Unavailable measurements may result from missing facility data, missing or insufficient population, or invalid geographic area sizes.

The `unavailable_reason()` method provides indicator-specific explanations. `CountIndicator` inherits the default implementation, while `PerKm2Indicator` and `Per10kResidentsIndicator` override it.

Negative facility counts are rejected. Differences are calculated as District B minus District A only when both values are available.

### Strategy Design Pattern

The `Indicator` abstract base class defines a common interface through the `calculate()` and `unit()` methods.

Three concrete strategies implement this interface:

- `CountIndicator` — total mapped facilities.
- `PerKm2Indicator` — mapped facilities per square kilometre.
- `Per10kResidentsIndicator` — mapped facilities per 10,000 residents.

The Strategy pattern allows different calculations to be selected without modifying the `compare_areas()` function. This reduces conditional logic and supports the Open/Closed Principle.

### Architecture Boundaries

The Domain Layer operates on plain Python objects and contains no Streamlit, GeoPandas, Folium, OSMnx, or external API dependencies.

Geographic processing, spatial joins, and raw OSM `opening_hours` interpretation belong to the Infrastructure Layer. The Domain Layer receives prepared counts, area information, and normalized availability statuses.

The original `core/methods.py` aggregation implementation remains in place until the new Application and Infrastructure layers are integrated.

## 6. Automated Testing

The project uses **pytest** to verify domain behavior, business rules, and edge cases. Tests are organized according to the corresponding domain modules.

### Test Structure

```text
tests/geo_analysis/domain/
├── test_filters.py
├── test_indicators.py
├── test_point_of_interest.py
├── test_comparison.py
└── test_saturday_availability.py
```

### Test Coverage

| Test Module | Test Cases | Verified Behavior |
|---|---:|---|
| `test_filters.py` | 4 | Category filtering, multiple values, missing columns and the All option. |
| `test_indicators.py` | 15 | Facility counts, density calculations, population thresholds and invalid inputs. |
| `test_point_of_interest.py` | 9 | Valid, missing and invalid geographic coordinates. |
| `test_comparison.py` | 7 | Three-source comparisons, missing versus zero, insufficient population, invalid values and unavailable-value explanations. |
| `test_saturday_availability.py` | 3 | OPEN, CLOSED, UNKNOWN and empty veterinary datasets. |
| **Total** | **38** | **All tests passing** |

### Test-Driven Development (TDD)

The implementation follows the Red–Green–Refactor approach:

1. **RED:** Write tests specifying the expected behavior and confirm that they fail before implementation.
2. **GREEN:** Implement the required functionality and confirm that the tests pass.
3. **REFACTOR:** Improve the implementation while preserving passing tests.

Separate RED and GREEN commits provide evidence that tests were written before the corresponding implementations.

Examples from the Git history:

| Feature | RED Commit | GREEN Commit |
|---|---|---|
| Population-based indicator | `41d75f0` | `9077210` |
| Count and density indicators | `f808c40` | `28dc97e` |
| PointOfInterest | `133017e` | `5e74923` |
| District comparison | `65eab5a` | `8f98d38` |
| Saturday availability | `506cf2e` | `a8217f0` |
| Unavailable comparison reasons | `34eeea5` | `4da3442` |

Additional district-comparison edge-case tests were committed as `7bf1d41`.

### Running the Tests

From the repository root, activate the virtual environment:

```bash
source .venv/bin/activate
```

Run the complete test suite:

```bash
python -m pytest -q
```

Run the domain tests with detailed output:

```bash
python -m pytest -v tests/geo_analysis/domain/
```

### Verified Test Results

The tests were executed locally using Python 3.12.8 and pytest 9.2.0.

```text
..................................... [100%]
38 passed in 0.62s
```
**Result:** All 38 tests passed. The Domain Layer was also manually checked for prohibited framework imports.

Application-layer, Infrastructure integration and AST-based architecture tests will be added as the remaining Exercise 2 layers are completed.

## 7. Planned Future Improvements

Based on the team's Event Storming and prioritization, three future functionalities were selected.

### Priority 1 — District Comparison

Allow dog owners to compare two Berlin districts side by side using dog parks, veterinary clinics, and pet shops.

Both districts will use the same selected indicator: total count, per km², or per 10,000 residents. Results will include unavailable values and relevant data-quality warnings.

**Estimated effort:** MEDIUM.

**Implementation status:** Domain Layer completed and tested. The `compare_areas()` function supports two-district comparisons across multiple facility sources using the Count, PerKm2, and Per10kResidents indicator strategies. Missing data, zero values, invalid area sizes, and insufficient population are covered by unit tests.

Application Layer orchestration, repository integration, quality-warning explanations, and the Streamlit comparison interface remain in development.

### Priority 2 — Saturday Veterinary Availability

Allow users to filter veterinary clinics according to their recorded opening hours for a selected Saturday date.

OSM `opening_hours` expressions will be evaluated using a suitable parser. The result will be classified as:

- `OPEN` — an opening interval is confirmed by the evaluated schedule.
- `CLOSED` — no opening interval is confirmed for that date.
- `UNKNOWN` — the schedule is missing, invalid, ambiguous, or unsupported.

These results describe recorded opening hours, not guaranteed real-world availability.

**Estimated effort:** HIGH.

**Implementation status:** Domain Layer completed and tested. `SaturdayStatus`, `SaturdayVet`, and `SaturdayAvailabilitySummary` support the classification and aggregation of veterinary clinics using OPEN, CLOSED, and UNKNOWN statuses.

Parsing raw OSM `opening_hours` expressions, evaluating a selected Saturday date, and connecting the feature to the Application, Infrastructure, and Streamlit layers remain in development.

### Priority 3 — Cross-Source AI Chatbot

Extend the chatbot to use all three pet-related data sources together:

- Dog parks
- Veterinary clinics
- Pet shops

Geo Analysis will calculate district statistics across the three sources. The chatbot will receive structured statistics, source dates, and quality warnings to generate evidence-based explanations.

**Estimated effort:** HIGH.

**Implementation status:** Planned. The existing chatbot processes statistics from the currently selected data source. The extension to include all three sources, their download dates, and associated quality warnings has not yet been implemented.

## 8. Data Sources and Limitations

The application uses OpenStreetMap points of interest, Berlin geographic boundaries, and population data.

**OpenStreetMap attribution:** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), licensed under ODbL.

Important technical and analytical considerations:

- **Coordinate order:** GeoPandas uses `(longitude, latitude)`, while Folium markers use `[latitude, longitude]`.
- **Geographic calculations:** Areas and distances are calculated using a projected metric coordinate reference system, such as EPSG:25833, rather than latitude/longitude degrees.
- **Mapping completeness:** OSM data is community-maintained and may contain missing or outdated information.
- **Mapping bias:** Central districts may be mapped more extensively than other areas. A low facility count does not necessarily mean poor service availability.
- **Population estimates:** District-level population values may involve approximations derived from postal-code-level data.
- **Opening hours:** Veterinary opening-hours information may be missing, incomplete, or outdated.
- **AI reliability:** Chatbot-generated explanations should be checked against the actual aggregated data.

## 9. Academic Context and Generative AI Usage

This project was developed as part of **Advanced Software Engineering, Part II**, at Berliner Hochschule für Technik (BHT).

The exercise focuses on Event Storming, Domain-Driven Design, UML modeling, code restructuring, and Test-Driven Development principles.

Generative AI tools were used to assist with understanding DDD concepts, drafting documentation, suggesting code refactoring, and preparing unit tests.

The generated suggestions were reviewed, adapted, and tested by team members. The team remains responsible for the correctness and understanding of the submitted work.

## 10. Deployment

The application is deployed using **Streamlit Community Cloud**.

**Live Dashboard:** https://berlinbot-fw7vpvj2fryhv7kzhpilys.streamlit.app/

The existing Streamlit application remains the entry point, while the new DDD package structure provides a foundation for future development.
