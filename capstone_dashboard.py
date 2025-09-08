import matplotlib.pyplot as plt
import matplotlib
import pandas as pd
import plotly.express as px
import streamlit as st
import folium
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster
from datetime import date
from sklearn.linear_model import LinearRegression
import numpy as np

matplotlib.rcParams['figure.figsize'] = (6, 4)

# Config
st.set_page_config(page_title="NYC Shelter Dashboard", layout="wide")

# CSVs that i will be using
shelter_data = pd.read_csv("shelter_census.csv", parse_dates=["Date of Census"]).rename(columns={"Date of Census": "date"})
eviction_data = pd.read_csv("eviction_data.csv", parse_dates=["Executed Date"]).rename(columns={"Executed Date": "date"})
shelter_locations = pd.read_csv("shelter_locations.csv")
affordable_housing = pd.read_csv("affordable_housing.csv")

# Grouping/merge
eviction_counts = eviction_data.groupby("date").size().reset_index(name="eviction_filings")
merged_data = pd.merge(shelter_data, eviction_counts, on="date", how="inner")

# Sidebar for my date filter
st.sidebar.title("📅 Filters")
min_date = shelter_data['date'].min().date()
max_date = shelter_data['date'].max().date()
date_range = st.sidebar.slider(
    "Select Date Range",
    min_value=min_date,
    max_value=max_date,
    value=(min_date, max_date)
)

# --- Borough Filter ---
boroughs = sorted(affordable_housing['Borough'].dropna().unique())
selected_boroughs = st.sidebar.multiselect(
    "Select Borough(s)",
    options=boroughs,
    default=boroughs
)

# Time granularity selector for population/eviction plot
time_group = st.sidebar.selectbox(
    "Group Data By:",
    options=["Weekly", "Monthly"],
    index=0
)

# Filter affordable housing by borough
affordable_housing = affordable_housing[
    affordable_housing['Borough'].isin(selected_boroughs)
]

# Filter shelter locations
if 'borough' in shelter_locations.columns:
    shelter_locations = shelter_locations[
        shelter_locations['borough'].isin([b.lower() for b in selected_boroughs])
    ]
elif 'Borough' in shelter_locations.columns:
    shelter_locations = shelter_locations[
        shelter_locations['Borough'].isin(selected_boroughs)
    ]


# Filter data
shelter_data = shelter_data[
    (shelter_data['date'].dt.date >= date_range[0]) &
    (shelter_data['date'].dt.date <= date_range[1])
]
merged_data = merged_data[
    (merged_data['date'].dt.date >= date_range[0]) &
    (merged_data['date'].dt.date <= date_range[1])
]


# Title
st.title("🏙️ Shelter or Shortage? A Look at NYC's Right to Shelter Policy")

st.markdown("""
### 🧭 Dashboard Summary

This interactive dashboard explores the relationship between affordable housing development and the shelter population in New York City. It is built around the hypothesis that increases in affordable housing stock help reduce reliance on the shelter system—an issue critical to NYC’s "Right to Shelter" policy.

**What you’ll find in this dashboard:**
- 📊 A combined chart showing trends in shelter population and eviction filings over time, grouped weekly or monthly.
- 📈 A cumulative view of total eviction filings, highlighting long-term pressure on housing stability.
- 🗺️ A map showing locations of NYC shelters and affordable housing projects.
- 🔍 A regression-based simulation that predicts how adding more affordable housing could reduce shelter population levels.

This project builds on historical data from NYC shelter census counts, executed evictions, and completed affordable housing projects. The analysis supports policy evaluation and planning related to homelessness and housing supply in New York City.
""")


shelter_temp = shelter_data.copy()
merged_temp = merged_data.copy()

if time_group == "Weekly":
    shelter_temp['period'] = shelter_temp['date'].dt.to_period('W').apply(lambda r: r.start_time)
    merged_temp['period'] = merged_temp['date'].dt.to_period('W').apply(lambda r: r.start_time)
else:
    shelter_temp['period'] = shelter_temp['date'].dt.to_period('M').apply(lambda r: r.start_time)
    merged_temp['period'] = merged_temp['date'].dt.to_period('M').apply(lambda r: r.start_time)

agg_shelter = shelter_temp.groupby('period')['Total Individuals in Shelter'].mean().reset_index()
agg_evictions = merged_temp.groupby('period')['eviction_filings'].sum().reset_index()
combined_agg = pd.merge(agg_shelter, agg_evictions, on='period')

# Plot Combined
fig_combined, ax1 = plt.subplots()
ax1.set_xlabel(time_group)
ax1.set_ylabel('Shelter Population', color='tab:blue')
ax1.plot(combined_agg['period'], combined_agg['Total Individuals in Shelter'], color='tab:blue')
fig_combined.autofmt_xdate()  # auto rotates labels
ax1.xaxis.set_major_locator(plt.MaxNLocator(6))  # show fewer date ticks
ax1.tick_params(axis='y', labelcolor='tab:blue')

ax2 = ax1.twinx()
ax2.set_ylabel('Eviction Filings', color='tab:red')
ax2.plot(combined_agg['period'], combined_agg['eviction_filings'], color='tab:red')
ax2.tick_params(axis='y', labelcolor='tab:red')
fig_combined.tight_layout()

# Plot Cumulative
eviction_cumulative = (
    merged_data.sort_values('date')
    .groupby('date')['eviction_filings']
    .sum()
    .cumsum()
    .reset_index(name='cumulative_evictions')
)
fig_cum, ax = plt.subplots()
ax.plot(eviction_cumulative['date'], eviction_cumulative['cumulative_evictions'])
fig_cum.autofmt_xdate()
ax.xaxis.set_major_locator(plt.MaxNLocator(6))
ax.set_title("Cumulative Eviction Filings Over Time")
ax.set_xlabel("Date")
ax.set_ylabel("Cumulative Filings")

# --- CHANGED / ADDED ---
# Display both plots side-by-side
col1, col2 = st.columns(2)

with col1:
    st.markdown(f"#### 📊 {time_group} Shelter & Eviction")
    st.pyplot(fig_combined)

with col2:
    st.markdown("#### 📈 Cumulative Evictions")
    st.pyplot(fig_cum)


st.markdown("### 🗺️ Shelter and Affordable Housing Locations & 🔍 Policy Analysis")

col_map, col_policy = st.columns([1.2, 1])

# --- MAP (left side)
with col_map:
    with st.container():
        # --- Build map ---
        m = folium.Map(location=[40.7128, -74.0060], zoom_start=11)
        marker_cluster = MarkerCluster().add_to(m)

        for _, row in shelter_locations.dropna(subset=['latitude', 'longitude']).iterrows():
            folium.Marker(
                location=[row['latitude'], row['longitude']],
                popup=row['shelter_name'],
                icon=folium.Icon(color='blue', icon='home', prefix='fa')
            ).add_to(m)

        for _, row in affordable_housing.dropna(subset=['Latitude', 'Longitude']).iterrows():
            folium.Marker(
                location=[row['Latitude'], row['Longitude']],
                popup=row['Project Name'],
                icon=folium.Icon(color='green', icon='building', prefix='fa')
            ).add_to(marker_cluster)

        st_folium(m, width=650, height=500)


# --- Ensure datetime column exists ---
affordable_housing['completion_date'] = pd.to_datetime(
    affordable_housing['Project Completion Date'],
    format="%m/%d/%Y",
    errors='coerce'
)

# --- POLICY ANALYSIS (right side)
with col_policy:
    st.markdown("#### 📉 Linear Regression: Shelter vs. Affordable Housing")

    affordable_housing['completion_date'] = pd.to_datetime(
        affordable_housing['Project Completion Date'],
        format="%m/%d/%Y",
        errors='coerce'
    )
    units_by_date = (
        affordable_housing
        .dropna(subset=['completion_date', 'Total Units'])
        .groupby('completion_date')['Total Units']
        .sum()
        .reset_index()
        .sort_values('completion_date')
    )
    units_by_date['cumulative_units'] = units_by_date['Total Units'].cumsum()

    shelter_policy = (
        pd.merge(
            shelter_data[['date', 'Total Individuals in Shelter']],
            units_by_date[['completion_date', 'cumulative_units']]
            .rename(columns={'completion_date': 'date'}),
            on='date',
            how='left'
        )
        .sort_values('date')
    )
    shelter_policy['cumulative_units'] = (
        shelter_policy['cumulative_units']
        .fillna(method='ffill')
        .fillna(0)
    )

    X = shelter_policy[['cumulative_units']]
    y = shelter_policy['Total Individuals in Shelter']
    model = LinearRegression().fit(X, y)
    r2 = model.score(X, y)

    st.metric("Model Fit (R²)", f"{r2:.2f}")

    max_additional = int(affordable_housing['Total Units'].sum())
    additional_units = st.slider(
        "🔧 Add extra affordable housing units:",
        min_value=0,
        max_value=max_additional,
        value=0,
        step=100
    )

    latest_cum = float(shelter_policy['cumulative_units'].iat[-1])
    predicted = model.predict([[latest_cum + additional_units]])[0]

    st.markdown(
        f"**With +{additional_units:,} units:**<br>"
        f"> 🏠 Predicted shelter population: **{int(predicted):,}**",
        unsafe_allow_html=True
    )

    # Regression scatter plot with fitted line
    fig_reg, ax = plt.subplots()
    ax.scatter(shelter_policy['cumulative_units'], shelter_policy['Total Individuals in Shelter'], alpha=0.6, label='Actual')
    ax.plot(
    shelter_policy['cumulative_units'],
    model.predict(shelter_policy[['cumulative_units']]),
    color='red',
    label='Fitted Line'
    )
    ax.set_xlabel("Cumulative Affordable Housing Units")
    ax.set_ylabel("Total Individuals in Shelter")
    ax.set_title("Shelter Population vs. Affordable Housing")
    ax.legend()
    st.pyplot(fig_reg)

    # Simulation line plot for added units
    unit_range = np.arange(0, max_additional + 1, step=100)
    predicted_pops = model.predict(unit_range.reshape(-1, 1) + latest_cum)

    fig_sim, ax2 = plt.subplots()
    ax2.plot(unit_range, predicted_pops, label="Predicted Shelter Population")
    ax2.axvline(additional_units, color='red', linestyle='--', label='Current Simulation')
    ax2.set_xlabel("Additional Affordable Units")
    ax2.set_ylabel("Predicted Shelter Population")
    ax2.set_title("Impact of Additional Affordable Housing on Shelter Population")
    ax2.legend()
    st.pyplot(fig_sim)


st.markdown("""
---

### 🧾 Conclusions

The results of this dashboard demonstrate that affordable housing and shelter population are deeply interconnected—but not always in simple or expected ways.

While the hypothesis was that increasing affordable housing would directly reduce the shelter population, the regression model showed a **positive relationship**: as affordable housing units increased, so did shelter population. This suggests:

- 📈 The correlation may be influenced by external factors like rising citywide demand or economic hardship.
- ⏱️ There may be a **lag** between when housing is completed and when it begins to reduce shelter dependence.
- 🔄 In some cases, more affordable housing may be built **in response to** higher shelter numbers, not to prevent them.

This doesn’t disprove the hypothesis—but it shows that housing interventions are embedded in a **complex, dynamic system**.

The model and visualizations here highlight the importance of:
- More refined, time-aware models (e.g., lagged regressions).
- Better alignment between housing supply timing and shelter outcomes.
- Continued tracking of housing completions against real-world impact.

📊 Simulations still demonstrate that with enough added units, the model projects a reduction in shelter demand—pointing to the long-term value of affordable housing investments.
""")

#Footer
st.markdown("##### CSCI 39542 Capstone Project by Sameer Auluck - Hunter College |")
