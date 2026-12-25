# Step 1: Event Storming & Context Map

- **Miro Board Link:** https://miro.com/app/board/uXjVEDx8y8g=/?share_link_id=765908506783
- **Board Image:** [event_storming.png](event_storming.png)
- **Context Map Image:** [context_map.png](context_map.png)

## 1. Actors

- **Developer:** Configures OSM tags, downloads datasets, and maintains automated tests.
- **Dog owner:** Main end-user exploring Berlin neighborhoods, filtering facilities, comparing areas, and consulting the advisor.
- **System:** Automated internal processing that converts OSM features to points, performs spatial joins, calculates indicators, and generates quality reports.
- **LLM provider:** External AI service generating natural-language responses using the context supplied by BerlinBot.

## 2. Chronological Event Flow (Current App)

| # | Bounded Context | Actor | Command | Event (past tense) |
|---|---|---|---|---|
| 1 | Data Acquisition | Developer | Configure pet data sources | Data sources configured |
| 2 | Data Acquisition | Developer | Download OSM data | OSM data downloaded |
| 3 | Data Acquisition | System | Convert OSM features to points | Point locations created |
| 4 | Data Acquisition | System | Save CSV with download date | Dated CSV file saved |
| 5 | Visualization | Dog owner | Open the application | App started |
| 6 | Visualization | Dog owner | Choose a data source | Data source selected |
| 7 | Geo Analysis | System | Load resident counts | Resident counts loaded |
| 8 | Geo Analysis | System | Load areas and points | Areas and points loaded |
| 9 | Geo Analysis | System | Assign points to areas | Points assigned to PLZ areas and districts |
| 10 | Geo Analysis | System | Check data quality | Quality report created |
| 11 | Visualization | Dog owner | Choose a category | Category selected |
| 12 | Geo Analysis | System | Filter points by category | Points filtered by category |
| 13 | Visualization | Dog owner | Choose PLZ or district | Area unit selected |
| 14 | Visualization | Dog owner | Choose comparison metric | Comparison metric selected |
| 15 | Geo Analysis | System | Calculate selected indicator | Indicator calculated |
| 16 | Visualization | Dog owner | Choose map view | Map view selected |
| 17 | Visualization | System | Display map | Map displayed |
| 18 | Visualization | System | Show key figures | Key figures displayed |
| 19 | Visualization | Dog owner | Download aggregated table | Table downloaded as CSV |
| 20 | Chat Assistant | Dog owner | Ask the advisor | Question submitted |
| 21 | Chat Assistant | System | Prepare selected-source dashboard context | Chat context prepared |
| 22 | Chat Assistant | System | Request LLM response | Request sent to LLM |
| 23 | Chat Assistant | LLM provider | Return generated response | Answer received |
| 24 | Chat Assistant | System | Display answer | Advice displayed |

## 3. Future Events & Priorities

The following events describe planned development, not functionality already implemented.

1. **Three-source district comparison calculated (Priority 1):** Compare two Berlin districts using the same indicator across dog parks, veterinary clinics, and pet shops. Display values, differences, and relevant data-quality warnings.
2. **Saturday availability classified (Priority 2):** Evaluate veterinary opening-hours information for a selected Saturday and classify each schedule as OPEN, CLOSED, or UNKNOWN.
3. **Three-source chatbot context prepared (Priority 3):** Combine calculated district statistics, source dates, and quality warnings to support evidence-based chatbot explanations.
4. **Additional automated tests passed:** Extend tests for domain calculations, comparisons, and missing-data handling.
5. **Dog park boundaries displayed:** Preserve and display original polygon boundaries instead of relying exclusively on centroid points.

## 4. Hotspots — Open Questions, Risks & Planned Resolutions

### 4.1 Geometric Representation

**Hotspot:** Large off-leash forest zones, such as Grunewald and Hakenfelde, are represented by single centroid points. Their shape, size, and entrance locations may not be visible.

**Planned resolution:** Preserve original polygon geometries in a future data-acquisition improvement while retaining point representations for existing analysis.

### 4.2 OSM Coverage and Interpretation

**Hotspot:** The team's analyzed dataset contained 73 mapped dog parks, with 135 of 190 PLZ areas containing no mapped dog parks. Missing OSM features may produce misleading conclusions about service availability.

**Planned resolution:** Display source dates and quality warnings. Interpret zero counts as no facilities found in the available OSM data, not proof that no real facilities exist.

### 4.3 Comparable Indicators

**Hotspot:** Rankings may change depending on whether facilities are compared by total count, per km², or per 10,000 residents.

**Planned resolution:** Use the same selected indicator and units for both districts. Treat unavailable measurements separately from valid zero counts.

### 4.4 Saturday Veterinary Availability

**Hotspot:** Veterinary clinic opening-hours values are stored as raw OSM strings. Simple text matching cannot reliably distinguish Saturday opening from closure or handle exceptions and missing information.

**Planned resolution:** Evaluate opening-hours expressions using a suitable OSM-compatible parser for a selected Saturday date.

Classify schedules as:

- **OPEN:** A supported, evaluated schedule confirms an opening interval.
- **CLOSED:** A supported, evaluated schedule confirms no opening interval.
- **UNKNOWN:** The opening-hours information is missing, invalid, ambiguous, or unsupported.

Recorded schedules do not guarantee actual clinic availability.

**Estimated effort:** HIGH.

### 4.5 Single-Source Chatbot

**Hotspot:** The existing chatbot receives statistics for the currently selected data source rather than combining dog parks, veterinary clinics, and pet shops.

**Planned resolution:** Geo Analysis will calculate district statistics across all three stored facility sources. The Chat Assistant will prepare a structured Comparison context containing those statistics, source dates, and quality warnings.

The LLM will explain the calculated evidence rather than invent facility counts.

**Estimated effort:** HIGH.

## 5. Bounded Contexts & Context Map

### Bounded Contexts

1. **Data Acquisition (`data_acquisition`):** Events 1–4. OSM tag configuration, data downloading, point conversion, and dated CSV storage.
2. **Geo Analysis (`geo_analysis`):** Events 7–10, 12, and 15. Spatial joins, area aggregation, indicator calculations, category filtering, and data-quality checks.
3. **Visualization (`visualization`):** Events 5–6, 11, 13–14, and 16–19. Streamlit controls, Folium maps, KPI cards, and CSV export.
4. **Chat Assistant (`chat_assistant`):** Events 20–24. Dashboard context preparation, prompt construction, LLM interaction, and response display.

### Context Map — Data Contracts

**Data Acquisition → Geo Analysis**

- Cleaned POI CSV files with download dates.

**Geo Analysis → Visualization**

- **Current:** Aggregated indicators.
- **Planned:** District comparison results.

**Geo Analysis → Chat Assistant**

- **Current:** Selected-source statistics + quality report.
- **Planned:** Three-source statistics + quality warnings.

The four bounded contexts and their relationships remain unchanged. The planned extensions build on the existing information flows.

## 6. Implementation Status

BerlinBot currently provides OSM data processing, geographic analysis, visualization, and selected-source chatbot responses.

District comparison, Saturday availability classification, and three-source chatbot advice are planned enhancements.

The revised UML diagrams describe the proposed architecture for these features. Their inclusion does not imply that the corresponding Python classes or application use cases have already been implemented.
