import pandas as pd
import streamlit as st

st.set_page_config(page_title="Egypt Weather Dashboard", page_icon="☀️", layout="wide")

st.title("☀️ Egypt Weather Daily Dashboard")
st.caption("Automated pipeline using GitHub Actions + DuckDB + dbt")

@st.cache_data
def load_data():
    df = pd.read_csv("data/published/fct_weather_daily.csv")
    dt = pd.to_datetime(df["weather_date"])
    df["month"] = dt.dt.to_period("M").astype(str)
    df["weather_date"] = dt.dt.strftime("%Y-%m-%d")
    return df

df = load_data()

# Sidebar filter
cities = ["All"] + sorted(df["city"].unique().tolist())
selected_city = st.sidebar.selectbox("Select City", cities)

filtered = df if selected_city == "All" else df[df["city"] == selected_city]

# KPIs
col1, col2, col3 = st.columns(3)
col1.metric("Average Temp (°C)", f"{filtered['temp_mean'].mean():.1f}")
col2.metric("Max Temp (°C)", f"{filtered['temp_max'].max():.1f}")
col3.metric("Total Records", len(filtered))

st.divider()

# Monthly average temperature per city
st.subheader("Monthly Average Temperature by City")
monthly = (
    filtered.groupby(["month", "city"], as_index=False)["temp_mean"]
    .mean()
    .pivot(index="month", columns="city", values="temp_mean")
)
st.line_chart(monthly)

# Hottest days
st.subheader("Top 10 Hottest Days")
hottest = filtered.sort_values("temp_max", ascending=False).head(10)[
    ["city", "weather_date", "temp_max", "temp_min", "temp_mean", "heat_category"]
]
st.dataframe(hottest, use_container_width=True, hide_index=True)
