# Glossary — Berlin Dog & Pet-Friendly Neighborhood Guide

| Term | Meaning |
| :--- | :--- |
| **Dog owner** | Main user; looks for a Berlin neighbourhood that is good for living with a dog. |
| **Data source** | One kind of OSM object defined in `config.py` by its tag (e.g., dog parks = `leisure=dog_park`). |
| **Point of interest (POI)** | One OSM object, stored as one point with name, lat, and lon. |
| **Dog park** | An OSM area where dogs may run off-leash. |
| **Chat assistant** | The "Pet Relocation & Dog-Owner Advisor": an LLM that answers using only the current table and quality report. |
| **Area** | A part of Berlin used for comparing: postal code area (`PLZ`, 190) or district (`Bezirk`, 12). |
| **Spatial join** | Assigning each POI to the area whose border it lies within. |
| **Indicator** | The comparison metric per area: count, per km², or per 10,000 residents. |
| **Data quality report** | Automatic checks: missing names, duplicates, points outside Berlin, and postcode match. |
| **Gap (underserved area)** | An area with a low indicator value, indicating either a real lack of supply or missing OSM data. |