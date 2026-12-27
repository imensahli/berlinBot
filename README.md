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
│           └── test_filters.py
│
├── docs/
├── datasets/
├── requirements.txt
└── README.md
```

The existing `core/` modules remain in place. The new packages represent the initial DDD structure and are intended to support gradual refactoring.

### Architecture Diagrams and Exercise Documentation

The following documents describe our Event Storming, bounded contexts, UML models, and selected development priorities.

| Document | Link |
|---|---|
| Event Storming and Context Map | [Step 1 Documentation](docs/event_storming.md) |
| Bounded Context Map | [Context Map](docs/context_map.png) |
| Domain Glossary | [Glossary](docs/glossary.md) |
| Priorities and User Stories | [Step 2 Documentation](docs/priorities_and_user_stories.md) |
| Use Case Diagram | [Use Case Diagram](docs/use_case.png) |
| Proposed Class Diagram | [Class Diagram](docs/class_diagram.png) |
| Proposed Sequence Diagram | [Sequence Diagram](docs/sequence.png) |
| DDD Folder Structure | [Folder Structure](docs/DDD_folder_structure.png) |
| Automated Test Evidence | [Pytest Screenshot](docs/pytest.png) |

The UML class and sequence diagrams describe proposed extensions. The district comparison, Saturday veterinary filter, and three-source chatbot are not yet implemented.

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

## 6. Automated Testing

The project uses **pytest** to verify the behavior of the extracted domain logic.

The tests are located in:

`tests/geo_analysis/domain/test_filters.py`

Four unit tests were implemented:

| Test | Purpose |
|---|---|
| `test_filter_multivalued_category` | Verifies filtering of semicolon-separated category values. |
| `test_filter_all` | Verifies that selecting All returns every location. |
| `test_filter_pet_shop` | Verifies that only pet shops are returned when selected. |
| `test_missing_column` | Verifies that a missing category column is handled safely. |

### Running Tests

From the repository root, activate the virtual environment:

```bash
source .venv/bin/activate
```

Install pytest if necessary:

```bash
python -m pip install pytest
```

Run the unit tests:

```bash
python -m pytest -v tests/geo_analysis/domain/test_filters.py
```

### Verified Test Results

The tests were executed locally using Python 3.12.8 and pytest 9.2.0.

```text
test_filter_multivalued_category PASSED
test_filter_all PASSED
test_filter_pet_shop PASSED
test_missing_column PASSED

4 passed in 4.42s
```

**Result:** All four automated unit tests passed.

The existing Streamlit application was also started successfully after the refactoring, confirming that the application remains accessible with the new package structure.

## 7. Planned Future Improvements

Based on the team's Event Storming and prioritization, three future functionalities were selected.

### Priority 1 — District Comparison

Allow dog owners to compare two Berlin districts side by side using dog parks, veterinary clinics, and pet shops.

Both districts will use the same selected indicator: total count, per km², or per 10,000 residents. Results will include unavailable values and relevant data-quality warnings.

**Estimated effort:** MEDIUM.

### Priority 2 — Saturday Veterinary Availability

Allow users to filter veterinary clinics according to their recorded opening hours for a selected Saturday date.

OSM `opening_hours` expressions will be evaluated using a suitable parser. The result will be classified as:

- `OPEN` — an opening interval is confirmed by the evaluated schedule.
- `CLOSED` — no opening interval is confirmed for that date.
- `UNKNOWN` — the schedule is missing, invalid, ambiguous, or unsupported.

These results describe recorded opening hours, not guaranteed real-world availability.

**Estimated effort:** HIGH.

### Priority 3 — Cross-Source AI Chatbot

Extend the chatbot to use all three pet-related data sources together:

- Dog parks
- Veterinary clinics
- Pet shops

Geo Analysis will calculate district statistics across the three sources. The chatbot will receive structured statistics, source dates, and quality warnings to generate evidence-based explanations.

**Estimated effort:** HIGH.

These are planned improvements rather than features completed during the initial DDD restructuring task.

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
