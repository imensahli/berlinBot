# 🐕 Berlin Dog & Pet-Friendly Neighborhood Guide

An interactive Streamlit & OpenStreetMap (OSM) geovisualization app designed to help dog owners in Berlin compare off-leash dog parks (`leisure=dog_park`), veterinary clinics (`amenity=veterinary`), and pet shops (`shop=pet`) across postal codes (`PLZ`) and districts (`Bezirk`).


- **Streamlit App:** [Open Live App](https://berlinbot-fw7vpvj2fryhv7kzhpilys.streamlit.app/)
- **Project Documentation:** [View Documentation (PDF)](documentation.pdf)

## Features
- **Interactive Maps:** Choropleth, Heatmap, and Clustered Point views built with Folium and GeoPandas.
- **Demographic Normalization:** Compare raw counts, density per km², and supply per 10,000 residents.
- **Automated Data Quality Checks:** Inspect missing names, surface tags, near-duplicates, and postcode consistency.
- **AI Relocation Assistant:** Built-in LLM chat assistant grounded in the active dashboard view and data quality report.

## Local Setup
1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt

