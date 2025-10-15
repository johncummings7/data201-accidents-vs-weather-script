import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import io

# ============= Load Data =============
DATA_PATH = "Calgary_Weather_Incidents_2020_2025.csv"
df = pd.read_csv(DATA_PATH)

# Parse datetime & add month
df['date'] = pd.to_datetime(df['date'])
df['month'] = df['date'].dt.month

# Numeric weather columns
numeric_cols = [
    "temp", "tempmax", "tempmin", "humidity", "precip",
    "snow", "snowdepth", "windspeed", "windgust",
    "visibility", "cloudcover"
]

# Categorical weather columns
categorical_cols = ["conditions", "month"]

# ============= Display name mapping =============
display_names = {
    "temp": "Average Temperature (°C)",
    "tempmax": "Maximum Temperature (°C)",
    "tempmin": "Minimum Temperature (°C)",
    "humidity": "Humidity (%)",
    "precip": "Precipitation (mm)",
    "snow": "Snowfall (cm)",
    "snowdepth": "Snow Depth (cm)",
    "windspeed": "Average Wind Speed (km/h)",
    "windgust": "Wind Gust (km/h)",
    "visibility": "Visibility (km)",
    "cloudcover": "Cloud Cover (%)",
    "conditions": "Weather Conditions",
    "month": "Month of Year"
}

# ============= Binning Rules =============
binning_rules = {
    "temp": [-50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50],
    "tempmax": [-50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50],
    "tempmin": [-50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50],
    "humidity": [0, 25, 50, 75, 100],
    "precip": [-0.1, 0, 1, 5, 10],
    "snow": [-0.1, 0, 1, 5, 10],
    "snowdepth": [-0.1, 0, 1, 5, 10],
    "windspeed": [0, 10, 20, 40, 100],
    "windgust": [0, 20, 40, 60, 120],
    "visibility": [0, 2, 5, 10, 20, 100],
    "cloudcover": [0, 25, 50, 75, 100]
}

# ============= Streamlit Interface =============
st.set_page_config(page_title="Traffic Incidents & Weather Analysis", layout="wide")
st.title("Traffic Incidents & Weather Analysis (Calgary 2020–2025)")
st.write("Analyze how weather factors (temperature, precipitation, visibility, etc.) relate to pedestrian traffic incidents.")

# Sidebar
st.sidebar.header("Analysis Options")
analysis_type = st.sidebar.selectbox(
    "Choose analysis type",
    [
        "Scatter (Incidents vs Weather Metric)",
        "Average Incidents by Metric (Categorical or Binned)",
        "Daily Incident Time Series"
    ],
    index = 1
)

# Helper: reverse lookup from display name to column name
def get_col_from_display(display_label):
    for k, v in display_names.items():
        if v == display_label:
            return k
    return display_label

# ============= Visualization Functions =============

def plot_scatter(x_col):
    fig, ax = plt.subplots()
    ax.scatter(df[x_col], df["incident_count"], alpha=0.5)
    ax.set_xlabel(display_names.get(x_col, x_col))
    ax.set_ylabel("Number of Incidents")
    ax.set_title(f"Incidents vs {display_names.get(x_col, x_col)}")
    st.pyplot(fig)

    # --- Download button ---
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    st.download_button(
        label="Download Graph as PNG",
        data=buf.getvalue(),
        file_name=f"incidents_vs_{x_col}.png",
        mime="image/png"
    )

def plot_bar(group_col):
    """Plot average incidents by categorical column, sorted descending."""
    means = (
        df.groupby(group_col, observed=False)["incident_count"]
        .mean()
        .sort_values(ascending=False)
    )
    fig, ax = plt.subplots()
    means.plot(kind="bar", ax=ax, color="#4a90e2")
    ax.set_xlabel(display_names.get(group_col, group_col))
    ax.set_ylabel("Average Daily Incidents")
    ax.set_title(f"Average Incidents by {display_names.get(group_col, group_col)}")
    plt.xticks(rotation=45, ha="right")
    st.pyplot(fig)
    st.dataframe(means.reset_index().rename(columns={"incident_count": "Avg Incidents"}))

    # --- Download button ---
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    st.download_button(
        label="Download Graph as PNG",
        data=buf.getvalue(),
        file_name=f"average_incidents_by_{group_col}.png",
        mime="image/png"
    )

def average_by_binned_metric(metric):
    """Plot binned averages, sorted by bin order."""
    bins = binning_rules[metric]
    labels = [f"{bins[i]}–{bins[i+1]}" for i in range(len(bins)-1)]
    df[f"{metric}_bin"] = pd.cut(df[metric], bins=bins, labels=labels, include_lowest=True, ordered=True)

    means = (
        df.groupby(f"{metric}_bin", observed=False)["incident_count"]
        .mean()
        .reindex(labels)
    )

    fig, ax = plt.subplots()
    means.plot(kind="bar", ax=ax, color="#f39c12")
    ax.set_xlabel(display_names.get(metric, metric))
    ax.set_ylabel("Average Daily Incidents")
    ax.set_title(f"Average Incidents by {display_names.get(metric, metric)}")
    plt.xticks(rotation=45, ha="right")
    st.pyplot(fig)
    st.dataframe(means.reset_index().rename(columns={"incident_count": "Avg Incidents"}))

    # --- Download button ---
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    st.download_button(
        label="Download Graph as PNG",
        data=buf.getvalue(),
        file_name=f"average_incidents_by_{metric}.png",
        mime="image/png"
    )

def plot_time_series():
    """Plot incident counts over time, sorted chronologically."""
    ts = df.set_index("date")["incident_count"].sort_index()
    fig, ax = plt.subplots(figsize=(10, 4))
    ts.plot(ax=ax, color="#27ae60")
    ax.set_ylabel("Number of Incidents")
    ax.set_title("Daily Incidents Over Time")
    st.pyplot(fig)
    st.write(ts.describe())

    # --- Download button ---
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    st.download_button(
        label="Download Graph as PNG",
        data=buf.getvalue(),
        file_name="daily_incidents_timeseries.png",
        mime="image/png"
    )


# ============= Main Logic =============
if analysis_type == "Scatter (Incidents vs Weather Metric)":
    metric_label = st.sidebar.selectbox("Choose weather metric", [display_names[c] for c in numeric_cols])
    metric = get_col_from_display(metric_label)
    plot_scatter(metric)

elif analysis_type == "Average Incidents by Metric (Categorical or Binned)":
    metric_label = st.sidebar.selectbox("Choose metric", [display_names[c] for c in categorical_cols + list(binning_rules.keys())])
    metric = get_col_from_display(metric_label)
    if metric in categorical_cols:
        plot_bar(metric)
    else:
        average_by_binned_metric(metric)

elif analysis_type == "Daily Incident Time Series":
    plot_time_series()

st.sidebar.write("---")
st.sidebar.info("Created by JP Cummings — Data Science Project (University of Calgary)")

