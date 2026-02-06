import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="World Bank Dashboard", layout="wide")

st.title("🌍 World Bank: Population & GDP Analysis")

@st.cache_data
def load_data():
    pop = pd.read_excel("population.xls", header=3)
    gdp = pd.read_excel("gdp.xls", header=3)

    pop.columns = pop.columns.str.strip()
    gdp.columns = gdp.columns.str.strip()

    pop = pop.rename(columns={"Country Name": "Country"})
    gdp = gdp.rename(columns={"Country Name": "Country"})

    pop = pop.drop(columns=["Country Code", "Indicator Name", "Indicator Code"])
    gdp = gdp.drop(columns=["Country Code", "Indicator Name", "Indicator Code"])

    pop_long = pop.melt(id_vars=["Country"], var_name="Year", value_name="Population")
    gdp_long = gdp.melt(id_vars=["Country"], var_name="Year", value_name="GDP")

    pop_long["Year"] = pop_long["Year"].astype(int)
    gdp_long["Year"] = gdp_long["Year"].astype(int)

    data = pd.merge(pop_long, gdp_long, on=["Country", "Year"])
    data.dropna(inplace=True)

    data["GDP_per_capita"] = data["GDP"] / data["Population"]

    return data


data = load_data()

st.sidebar.header("Filters")

year = st.sidebar.slider(
    "Select Year",
    int(data["Year"].min()),
    int(data["Year"].max()),
    int(data["Year"].max())
)

countries = st.sidebar.multiselect(
    "Select Countries",
    options=sorted(data["Country"].unique()),
    default=["United States", "China", "India"]
)

metric = st.sidebar.selectbox(
    "Select Metric",
    ["Population", "GDP", "GDP_per_capita"]
)

filtered = data[(data["Year"] == year) & (data["Country"].isin(countries))]

st.subheader(f"{metric} Over Time")

time_data = data[data["Country"].isin(countries)]

fig1, ax1 = plt.subplots(figsize=(10,6))
sns.lineplot(data=time_data, x="Year", y=metric, hue="Country", ax=ax1)
st.pyplot(fig1)

st.subheader(f"{metric} Comparison in {year}")

fig2, ax2 = plt.subplots(figsize=(10,6))
sns.barplot(data=filtered, x=metric, y="Country", ax=ax2)
st.pyplot(fig2)

st.subheader("GDP vs Population (Selected Year)")

year_data = data[data["Year"] == year]

fig3, ax3 = plt.subplots(figsize=(10,6))
sns.scatterplot(data=year_data, x="Population", y="GDP", ax=ax3)
st.pyplot(fig3)
