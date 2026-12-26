# Architecture Layer Map — Exercise 2

## 1. Purpose

BerlinBot retains four bounded contexts — Data Acquisition, Geo Analysis, Visualization and Chat Assistant. Geo Analysis owns the rules for comparing two districts across dog parks, veterinary clinics and pet shops. Its domain also summarizes veterinary availability for a selected Saturday.

## 2. Current architecture

The Streamlit entry point is `main.py`. The current dashboard combines geographic processing, indicator calculations and presentation in `core/methods.py`. The existing assistant uses the selected dashboard source and is implemented in `core/chat.py`. The reviewed layout has no separate Streamlit pages under `pages/`.

Category filtering and the new Geo Analysis domain models are already in `osm_berlin/geo_analysis/domain/`. The legacy dashboard still calculates indicators in `aggregate()`. Connecting the dashboard to the tested strategies will remove this duplication.

## 3. Function-to-layer mapping

Each row assigns one responsibility to one target file. Repeated function names show how a mixed function is split. Package paths are relative to `osm_berlin/`, except for `main.py` at the repository root. Section 4 lists the implemented modules. Other paths are proposed destinations. Cache rows apply to existing Streamlit decorators and do not require adding new caches.

| Function / module | Target file | Split needed? |
| :--- | :--- | :--- |
| `load_areas()` — boundary data | `geo_analysis/infrastructure/area_repository.py` | Yes. Read boundary files and construct geometries in the adapter. |
| `load_areas()` — Streamlit caching | `main.py` | Yes. Keep any Streamlit cache wrapper at the interface boundary. |
| `load_osm_points()` — facility data | `geo_analysis/infrastructure/area_repository.py` | Yes. Read stored OSM records and convert coordinates into geographic points in the adapter. |
| `load_osm_points()` — Streamlit caching | `main.py` | Yes. Keep any Streamlit cache wrapper outside the repository. |
| `preprop_resid()` | `geo_analysis/infrastructure/area_repository.py` | No. Standardize the population data before creating domain objects. |
| `assign_area()` | `geo_analysis/infrastructure/area_repository.py` | No. Use GeoPandas to assign points to postal areas and districts. |
| `residents_by_area()` | `geo_analysis/infrastructure/area_repository.py` | No. Resolve geographic assignments and aggregate population by area. |
| `category_options()` | `geo_analysis/domain/filters.py` | No. Derive category options from the supplied values using the existing tag-splitting rule. |
| `_split_values()` | `geo_analysis/domain/filters.py` | No. Already extracted. Split and normalize multi-valued OSM tags. |
| `filter_category()` | `geo_analysis/domain/filters.py` | No. Already extracted. Apply the selected category to the supplied records. |
| `aggregate()` — counts and area measurements | `geo_analysis/infrastructure/area_repository.py` | Yes. Count assigned points, join resident data and calculate area in km² using EPSG:25833. |
| `aggregate()` — minimum population | `geo_analysis/domain/area.py` | Yes. Use `Area.has_valid_population()` and `MIN_RESIDENTS`. Retire the duplicate `CFG["min_residents"]` check when migrating the dashboard. |
| `aggregate()` — indicator formulas | `geo_analysis/domain/indicators.py` | Yes. Delegate the calculation and any explanation of an unavailable rate to the selected strategy. |
| `aggregate()` — choice of calculation | `geo_analysis/application/use_cases.py` | Yes. Resolve the requested indicator using the strategies supplied by the composition root. |
| `quality_report()` — spatial checks | `geo_analysis/infrastructure/quality_adapter.py` | Yes. Measure distances, identify potential duplicates and check geographic assignments using GeoPandas. |
| `quality_report()` — quality rules | `geo_analysis/domain/quality.py` | Yes. Calculate missing-value and mismatch rates from plain observations and counts. |
| `quality_report()` — display formatting | `main.py` | Yes. Format percentages and labels for the displayed report. |
| `make_map()` | `visualization/infrastructure/folium_map.py` | No. Render prepared map data with Folium. Indicator calculation remains in Geo Analysis. |
| `prepare_source()` — loading and spatial joins | `geo_analysis/infrastructure/area_repository.py` | Yes. Load a stored source and assign its facilities to areas. |
| `prepare_source()` — source and quality coordination | `geo_analysis/application/use_cases.py` | Yes. Request source data and quality information through the application ports. |
| `prepare_source()` — Streamlit cache | `main.py` | Yes. Apply `st.cache_data` at the interface boundary. |
| `_download_date()` | `geo_analysis/infrastructure/area_repository.py` | No. Read the stored source date and preserve missing metadata. |
| `make_streamlit_app()` — widgets and output | `main.py` | Yes. Read controls, submit a request, display the result and offer the table download. |
| `make_streamlit_app()` — category filtering | `geo_analysis/domain/filters.py` | Yes. Reuse the existing filtering rules through the use case. |
| `make_streamlit_app()` — key figures | `geo_analysis/domain/summary.py` | Yes. Count areas with zero mapped facilities and select the highest and lowest eligible values before rendering. |
| `make_streamlit_app()` — workflow | `geo_analysis/application/use_cases.py` | Yes. Coordinate the dashboard operations and the new district comparison without importing Streamlit. |
| `build_context()` — source statistics | `geo_analysis/application/use_cases.py` | Yes. Return aggregate values, dates and quality notes so the assistant receives no raw points. |
| `build_context()` — assistant context | `chat_assistant/application/context_builder.py` | Yes. Assemble the selected-source context from prepared results. |
| `_secret()` | `main.py` | No. Read credentials when configuring the chat client and pass them to the provider adapter. |
| `_stream_answer()` | `chat_assistant/infrastructure/openai_client.py` | No. Isolate provider-specific requests and response handling behind `LLMClient`. |
| `render_chat()` — interaction | `main.py` | Yes. Collect questions, manage Streamlit session state and display answers. |
| `render_chat()` — request coordination | `chat_assistant/application/use_cases.py` | Yes. Build the prompt and call the injected `LLMClient` port. |
| `main()` — population file access | `geo_analysis/infrastructure/area_repository.py` | Yes. Keep population file reading and preprocessing together in the data adapter. |
| `main()` — composition root | `main.py` | Yes. Construct the adapters and use cases, inject dependencies and start the interface. |

### Worked example — target architecture for `aggregate()`

In the domain test, a district with three mapped clinics and 499 residents has a valid count of three. Its rate per 10,000 residents is unavailable.

1. The repository supplies the count, the population and the area in km².
2. `Area.has_valid_population()` checks the population against the single named threshold.
3. `Per10kResidentsIndicator` returns `None` for the rate and provides a population explanation through `unavailable_reason()`.
4. `compare_areas()` records the explanation in `reason_a` or `reason_b`. The difference is unavailable if either rate is missing.
5. The Streamlit page displays the result and explanation. It never repeats the threshold check.

A count of zero is valid when a source was loaded successfully and no matching facilities were mapped. When data is missing for just one district, omit that source key for the affected district. If both districts lack the source, the application must report the missing source in its quality notes because the domain function only compares keys present in at least one input.

## 4. Implemented domain components

These modules are in `osm_berlin/geo_analysis/domain/`.

| Module | Responsibility |
| :--- | :--- |
| `area.py` | Represent an area and check the minimum population for per-resident calculations. |
| `point_of_interest.py` | Represent a mapped facility and validate its coordinates. |
| `indicators.py` | Implement count, density and per-resident strategies with units and explanations. |
| `comparison.py` | Compare two areas by source and return values, differences and reasons for unavailable results. |
| `saturday_availability.py` | Represent normalized clinic statuses and summarize open, closed and unknown records. |
| `filters.py` | Split multi-valued tags and filter records by category. |

## 5. Target package dependencies

![Target Clean Architecture package dependencies](package_diagram.png)

The arrows show allowed dependencies. The interface constructs the concrete adapters in the composition root. The application uses the ports it defines, so the use case can run with a real repository or an in-memory fake.

| Layer | Allowed dependencies and responsibilities |
| :--- | :--- |
| Domain | Standard library, pandas and NumPy. No imports from outer layers, Streamlit, GeoPandas, Folium, OSMnx, network clients, LLM SDKs or `config.py`. |
| Application | Domain types and standard-library tools such as `typing.Protocol` and dataclasses. Define ports and use cases here. No infrastructure or UI imports. |
| Infrastructure | Application ports, domain types and external libraries. Keep Streamlit out of adapters. |
| Interface | Streamlit controls and presentation. Only the composition root connects concrete adapters to use cases. |

## 6. Integration priorities

### Priority 1 — District comparison

The target `CompareDistrictsUseCase.execute(request)` uses a repository port in `geo_analysis/application/ports.py`. It validates the two district selections, requests data for dog parks, veterinary clinics and pet shops, and calls `compare_areas()` with the same indicator for both districts.

The application returns a result containing the comparison and quality notes. An unknown district produces an explicit error or status. A missing measurement retains its explanation. The [sequence diagram](sequence.png) shows the four participants in this workflow.

### Priority 2 — Saturday veterinary availability

The domain already summarizes normalized statuses. The application will validate the selected Saturday and obtain schedule evaluations through a port. An infrastructure adapter will interpret OSM `opening_hours` for that date. Missing, invalid, ambiguous or unsupported schedules produce `UNKNOWN`. The page will display the summary and filter results returned by the use case.

### Chat Assistant — current refactor and future extension

The existing selected-source assistant will access the language-model service through the `LLMClient.ask(prompt)` port defined in `chat_assistant/application/ports.py`. The production adapter will handle provider-specific requests. Automated tests will use a `FakeClient` without network access. The assistant will receive aggregated statistics and relevant quality information.

Priority 3 will extend the assistant to explain results from all three facility sources together.

## 7. Verification and migration status

The local test run at commit `4da3442` reported **38 passing tests**. The [README](../README.md#6-automated-testing) records the domain tests and the Red–Green commit history.

The remaining integration work includes application tests with a fake repository, a real-adapter test using a fixture of at most 20 rows, and two AST import checks. The architecture tests must prevent framework imports in the domain and infrastructure imports in the application layer.

After each replacement passes its regression tests, switch the legacy callers to the new implementation. Remove duplicate calculations from `core/methods.py` once the original dashboard uses the tested domain rules.
