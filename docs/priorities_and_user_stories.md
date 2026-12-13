# Step 2: Decide What You Develop Further

**Project:** Berlin Dog & Pet-Friendly Neighborhood Guide  
**Repository:** `imensahli/berlinBot`  
**Course:** Advanced Software Engineering, Part II  
**University:** Berliner Hochschule für Technik

## Our Decision

We chose three functionalities with high value and realistic effort:

1. Compare two districts (Bezirke).
2. Saturday filter for veterinary clinics.
3. Chat assistant using all three data sources.

All three appear as future events in our Event Storming (Step 1).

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
| 1 | Compare two districts (Bezirke) side by side | HIGH | MEDIUM | Area type and metric can be chosen, but not two districts side by side. |
| 2 | Saturday filter for veterinary clinics | HIGH | MEDIUM | Filter lists raw opening-hours fragments, e.g. `Sa 10:00-12:00`. |
| 3 | Chat assistant using all three data sources | HIGH | MEDIUM | Assistant sees only the selected source and asks users to switch menus. |
| 4 | Expand automated tests for core functions | HIGH | MEDIUM | Part I app has no automated tests; Step 4 requires one initial test for a moved function. |
| 5 | Show dog parks as real boundaries, not points | MEDIUM | HIGH | Download keeps only centroids; changes in download and map needed. |
| 6 | Pet-friendliness score (all 3 sources combined) | HIGH | HIGH | Needs all 3 sources loaded and a weighting rule. |
| 7 | Improve missing facility names | MEDIUM | MEDIUM | 32 of 73 dog parks have no name; OSM limits what can be fixed. |

## 3. Selected Priorities

We chose candidates 1, 2 and 3 because they offer high value and realistic effort.

| Priority | Chosen functionality | Value | Effort |
|---|---|---|---|
| 1 | Compare two districts (Bezirke) side by side | HIGH | MEDIUM |
| 2 | Saturday filter for veterinary clinics | HIGH | MEDIUM |
| 3 | Chat assistant using all three data sources | HIGH | MEDIUM |

### Candidates Not Selected

| # | Candidate | Decision and reason |
|---|---|---|
| 4 | Expand automated tests | Not selected as a separate priority: we complete the required initial test in Step 4 and therefore prioritise three additional user-facing improvements for dog owners. |
| 5 | Dog parks as real boundaries | Not now: high effort (changes in download and map). |
| 6 | Pet-friendliness score | Not now: high effort (all 3 sources and a weighting rule). |
| 7 | Improve missing facility names | Not now: medium value (OSM limits what can be fixed). |

## 4. User Stories and Reasons

### Priority 1: Compare Two Districts

**User story:**

As a dog owner, I want to compare two Berlin districts (Bezirke) side by side using indicators for dog parks, veterinary clinics and pet shops, so that I can choose a district that better suits my dog's needs.

**Why this one:** It supports the relocation purpose and needs only the data and indicators we already have.

### Priority 2: Saturday Filter for Veterinary Clinics

**User story:**

As a dog owner, I want to filter veterinary clinics by whether they are open on Saturday, so that I can find a veterinary clinic available on a Saturday.

**Why this one:** The opening-hours data already exists, but the current filter shows only raw fragments, making it difficult to identify veterinary clinics available on Saturdays.

### Priority 3: Chat Assistant Using All Three Data Sources

**User story:**

As a dog owner, I want the chat assistant to consider dog parks, veterinary clinics and pet shops together, so that I can get a more complete recommendation about which Berlin district is suitable for living with a dog.

**Why this one:** The current assistant uses only the selected data source and asks users to switch categories for more information; combining all three sources would provide more complete relocation advice.