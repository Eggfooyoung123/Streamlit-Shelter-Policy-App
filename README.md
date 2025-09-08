# NYC Shelter Dashboard – Capstone Project by Sameer Auluck

Welcome to my NYC Shelter Dashboard! This Streamlit application is my final project for the CSCI 39542 Capstone. It explores the relationship between affordable housing development and shelter population levels in New York City using real historical data.

---

## Project Contents

- `captstone_dashboard.py`: Main Streamlit app script.
- CSV files:
  - `shelter_census.csv` – Daily shelter population counts.
  - `eviction_data.csv` – Executed evictions from NYC Marshal.
  - `shelter_locations.csv` – Coordinates and metadata on NYC shelters.
  - `affordable_housing.csv` – Affordable housing project data.

---

## How to Run the Dashboard

1. Ensure Python 3.9+ is installed.
2. Install required packages:

```bash
pip install -r requirements.txt

3. Run the app from terminal:

```bash
streamlit run captstone_dashboard.py
```

---

## 🧭 Dashboard Overview

This dashboard investigates how NYC’s production of affordable housing might influence the number of people relying on the city’s shelter system. The interface allows filtering by:
- 📅 Date range
- 🌆 Borough
- 📊 Time grouping: Weekly or Monthly

### Key Components:

- **Shelter Population vs. Evictions**: Combined time-series view showing shelter and eviction trends.
- **Cumulative Evictions**: Tracks overall filing volume across time.
- **Geospatial Map**: Interactive map of shelters and affordable housing locations.
- **Policy Analysis Section**:
  - Linear regression estimates how cumulative housing units relate to shelter population.
  - A simulation slider predicts the shelter population if additional affordable units were added.

---

## 🔍 Key Findings

- The model showed a **positive correlation** between cumulative affordable housing and shelter population, suggesting other variables (like city demand or policy lag) influence results.
- Simulations indicate that large-scale investment in affordable housing may help reduce reliance on shelters, but time lags and policy complexity should be considered.

---

## Notes

- The dashboard is optimized for desktop view.
- All maps use `folium` and may take a second to load.
- Best run in Chrome or Firefox.

---

**Sameer Auluck**  
CSCI 39542 – Hunter College  
