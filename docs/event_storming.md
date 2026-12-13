# Step 1: Event Storming & Context Map

* **Miro Board Link:** https://miro.com/app/board/uXjVEDx8y8g=/?share_link_id=765908506783
* **Board Image:** `docs/event_storming.png`
* **Context Map Image:** `docs/context_map.png`

## 1. Actors
* **Developer:** Configures OSM tags, downloads datasets, and maintains automated tests.
* **Dog owner:** Main end-user exploring Berlin neighborhoods, filtering facilities, comparing areas, and consulting the advisor.
* **System:** Automated internal pipeline that converts polygons to points, runs spatial joins, calculates indicators, and generates quality reports.
* **LLM provider:** External AI service generating natural-language relocation advice from the current dashboard context.

## 2. Chronological Event Flow (Current App)

| # | Bounded Context | Actor | Command | Event |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Data acquisition | Developer | Add pet sources to config | Data sources configured |
| 2 | Data acquisition | Developer | Download OSM data | OSM data downloaded |
| 3 | Data acquisition | System | Convert objects to points | Objects converted to points |
| 4 | Data acquisition | System | Save CSV + date | Data saved with download date |
| 5 | Visualization | Dog owner | Open app | App started |
| 6 | Geo analysis | System | Load residents | Residents loaded |
| 7 | Visualization | Dog owner | Choose "What are you looking for?" | Data source selected |
| 8 | Geo analysis | System | Load areas and points | Areas and points loaded |
| 9 | Geo analysis | System | Assign points to areas | Points assigned to PLZ and district |
| 10 | Geo analysis | System | Check data quality | Quality report created |
| 11 | Geo analysis | Dog owner | Filter by category | Points filtered by category |
| 12 | Geo analysis | Dog owner | Choose "Compare by area" | Area unit selected |
| 13 | Geo analysis | Dog owner | Choose "Comparison metric" | Indicator calculated |
| 14 | Visualization | Dog owner | Choose "Map view" | Map drawn |
| 15 | Visualization | System | Show key figures | Key figures shown |
| 16 | Visualization | Dog owner | Download table | Table downloaded as CSV |
| 17 | Chat assistant | Dog owner | Ask the advisor | Question sent with dashboard context |
| 18 | Chat assistant | LLM provider | Answer question | Advice shown |

## 3. Future Events & Priorities

1. **Districts compared** *(Priority 1)* — Side-by-side comparison of districts across multiple pet-friendliness indicators.
2. **Vets filtered by Saturday availability** *(Priority 2)* — Filtering veterinary clinics by weekend/Saturday opening hours.
3. **Chat answers generated across all 3 sources** *(Priority 3)* — Enabling the LLM advisor to synthesize responses using all data sources simultaneously.
4. **Tests passed** — Automated validation and quality checks across the data pipeline and spatial analysis modules.
5. **Dog park boundaries displayed** — Rendering exact polygon boundaries for dog parks on the map rather than single center points.

## 4. Hotspots (Open Questions & Risks)
* Large forest off-leash zones (e.g., Grunewald, Hakenfelde) are reduced to a single centroid point marker rather than polygon boundaries.
* Only 73 dog parks exist in OSM, leaving 135 of 190 PLZ areas at 0 — should districts (`Bezirk`) be the default view?
* Is `per 10,000 residents` or `per km²` better when comparing dense inner-city PLZs against large outer forest areas?
* The veterinary clinic filter currently exposes raw OSM `opening_hours` strings instead of a clean Saturday/weekend availability toggle.
* Does a value of `0` represent a true lack of pet infrastructure or incomplete volunteer mapping in OSM?
* The chat assistant currently only sees one selected data source at a time rather than combining dog parks, vets, and pet shops.

## 5. Bounded Contexts & Context Map

### Bounded Contexts
1. **Data acquisition (`data_acquisition`):** Events 1–4 (OSM tag configuration, Overpass download, centroid conversion, CSV storage).
2. **Geo analysis (`geo_analysis`):** Events 6, 8–13 (spatial join, area aggregation, indicator calculation, category filtering, data quality checks).
3. **Visualization (`visualization`):** Events 5, 7, 14–16 (Streamlit UI controls, Folium map rendering, KPI summary cards, CSV export).
4. **Chat assistant (`chat_assistant`):** Events 17–18 (dashboard context serialization, prompt construction, LLM response).

### Context Map
* `Data acquisition` ── *(Cleaned POI CSV files)* ──▶ `Geo analysis`
* `Geo analysis` ── *(Aggregated indicator table)* ──▶ `Visualization`
* `Geo analysis` ── *(Aggregated table + quality report)* ──▶ `Chat assistant`