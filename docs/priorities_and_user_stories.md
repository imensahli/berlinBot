# Step 2: Decide What You Develop Further

**Project:** Berlin Dog & Pet-Friendly Neighborhood Guide  
**Repository:** `imensahli/berlinBot`  
**Course:** Advanced Software Engineering, Part II  
**University:** Berliner Hochschule für Technik

## Our Decision

We selected three high-value functionalities for further development:

1. Compare two districts (Bezirke).
2. Saturday filter for veterinary clinics.
3. Chat assistant using all three data sources.

All three appear as future events in our Event Storming (Step 1). The features will be developed incrementally because Saturday schedule interpretation and multi-source chatbot integration require additional technical work.

## 1. Candidate Functionalities

Collected from our Event Storming board (Step 1), the exercise sheet's ideas, and our own ideas.

| # | Candidate functionality | Where it comes from |
|---|---|---|
| 1 | Compare two districts (Bezirke) side by side | Board, sheet idea |
| 2 | Saturday filter for veterinary clinics | Board |
| 3 | Chat assistant using all three data sources | Board, sheet idea |
| 4 | Expand automated tests for core functions | Board, sheet idea |
| 5 | Show dog parks as real boundaries, not points | Board |
| 6 | Pet-friendliness score (all 3 sources combined) | Own idea |
| 7 | Improve missing facility names | Own idea |

## 2. Value and Effort Ratings

Value represents the benefit for dog owners. Effort represents the team's estimate of the work required until the final project presentations.

| # | Candidate functionality | Value | Effort | What we found in the app and code |
|---|---|---|---|---|
| 1 | Compare two districts (Bezirke) side by side | HIGH | MEDIUM | Area type and metric can be chosen, but the app does not yet compare two districts across all three sources. Existing aggregation functions can be reused. |
| 2 | Saturday filter for veterinary clinics | HIGH | HIGH | The filter lists raw OSM opening-hours fragments. Reliable Saturday filtering requires parsing schedules, handling date-specific exceptions and distinguishing missing or unsupported values. |
| 3 | Chat assistant using all three data sources | HIGH | HIGH | The assistant currently receives only the selected source. Combined advice requires aggregating all three sources, preparing structured context and validating answers. |
| 4 | Expand automated tests for core functions | HIGH | MEDIUM | Part I initially had no automated tests; Step 4 introduced four category-filtering tests. |
| 5 | Show dog parks as real boundaries, not points | MEDIUM | HIGH | Download keeps only centroids; changes in download and map needed. |
| 6 | Pet-friendliness score (all 3 sources combined) | HIGH | HIGH | Needs all 3 sources loaded and a weighting rule. |
| 7 | Improve missing facility names | MEDIUM | MEDIUM | 32 of 73 dog parks have no name; OSM limits what can be fixed. |

## 3. Selected Priorities

We selected candidates 1, 2 and 3 because they offer high value for dog owners. Their implementation effort and technical risks were considered when planning the development order.

| Priority | Chosen functionality | Value | Effort |
|---|---|---|---|
| 1 | Compare two districts (Bezirke) side by side | HIGH | MEDIUM |
| 2 | Saturday filter for veterinary clinics | HIGH | HIGH |
| 3 | Chat assistant using all three data sources | HIGH | HIGH |

### Candidates Not Selected

| # | Candidate | Decision and reason |
|---|---|---|
| 4 | Expand automated tests | Not selected as a separate priority: we complete the required initial tests in Step 4 and therefore prioritise three additional user-facing improvements for dog owners. |
| 5 | Dog parks as real boundaries | Not now: high effort (changes in download and map). |
| 6 | Pet-friendliness score | Not now: high effort (all 3 sources and a weighting rule). |
| 7 | Improve missing facility names | Not now: medium value (OSM limits what can be fixed). |

## 4. User Stories and Reasons

### Priority 1: Compare Two Districts

**User story:**

As a dog owner, I want to compare two Berlin districts (Bezirke) side by side using indicators for dog parks, veterinary clinics and pet shops, so that I can choose a district that better suits my dog's needs.

**Why this one:** It supports the relocation purpose and needs only the data and indicators we already have.

**Business rules and acceptance criteria:**

- Users select two different Berlin districts.
- The comparison uses all three facility sources: dog parks, veterinary clinics and pet shops.
- Both districts use the same selected indicator and units.
- Missing or unavailable measurements are distinguished from valid zero counts.
- Results include relevant OSM data-quality limitations.

### Priority 2: Saturday Filter for Veterinary Clinics

**User story:**

As a dog owner, I want to filter veterinary clinics by their recorded opening hours for a selected Saturday, so that I can identify clinics that may be available on that date.

**Why this one:** The opening-hours data already exists, but the current filter shows only raw fragments, making it difficult to identify veterinary clinics potentially available on Saturdays.

**Business rules and acceptance criteria:**

- The user selects a Saturday date.
- OSM `opening_hours` expressions are evaluated using a suitable parser.
- Availability is classified as `OPEN`, `CLOSED` or `UNKNOWN`.
- `OPEN` means the evaluated schedule confirms an opening interval on the selected date.
- `CLOSED` means the evaluated schedule confirms no opening interval on that date.
- Missing, invalid, ambiguous or unsupported schedules are classified as `UNKNOWN`.
- Recorded opening hours are not treated as a guarantee of actual availability.

**Effort rationale:** HIGH effort because reliable interpretation requires handling OSM schedule syntax, exceptions, missing values and automated tests.

### Priority 3: Chat Assistant Using All Three Data Sources

**User story:**

As a dog owner, I want the chat assistant to consider dog parks, veterinary clinics and pet shops together, so that I can get a more complete recommendation about which Berlin district is suitable for living with a dog.

**Why this one:** The current assistant uses only the selected data source and asks users to switch categories for more information; combining all three sources would provide more complete relocation advice.

**Business rules and acceptance criteria:**

- The application obtains statistics from all three stored facility sources independently of the currently selected dashboard source.
- Geo Analysis calculates the district indicators before the information is sent to the chatbot.
- A Context Builder prepares structured statistics, source dates and quality warnings for the LLM.
- The chatbot explains the supplied results rather than inventing facility counts.
- Missing information and data-quality limitations are communicated clearly.
- The assistant does not claim that a district is universally best without an explicitly defined ranking method or user preferences.

**Effort rationale:** HIGH effort because the current application processes one selected source at a time for chatbot context. Multi-source advice requires additional data orchestration, context preparation and testing.

## 5. Planned Implementation Order

The selected features will be developed incrementally:

1. **District comparison:** Implement a reusable Geo Analysis use case that calculates indicators for two districts across all three sources.
2. **Three-source chatbot:** Reuse the calculated district statistics to build structured chatbot context and provide evidence-based explanations.
3. **Saturday veterinary filter:** Evaluate opening-hours expressions using a tested parser and explicit handling of unavailable information.

These are planned enhancements. Their inclusion in the documentation does not imply that they have already been implemented.
