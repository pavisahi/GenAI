from pathlib import Path

import plotly.express as px
import streamlit as st

from src.cleaning import add_clean_fields
from src.data_loader import load_results
from src.metrics import (
    accuracy_distrust,
    accuracy_trust,
    adoption_trust_gap,
    current_ai_adoption,
    frustration_shares,
    grouped_metric,
)


st.set_page_config(page_title="AI Adoption & Learning Explorer", page_icon="◈", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&display=swap');
    :root { --ink:#17211f; --muted:#61706b; --paper:#f4f1e9; --mint:#c7e8d4; --coral:#ef765e; --line:#d9d7ca; }
    .stApp { background:var(--paper); color:var(--ink); }
    .block-container { max-width:1400px; padding:3.4rem 4rem 4rem; }
    h1,h2,h3,p,div { font-family:'Space Grotesk', sans-serif; }
    h1 { font-size:clamp(2.5rem,5vw,5.4rem); line-height:.96; letter-spacing:0; max-width:850px; margin-bottom:1.2rem; }
    h2 { font-size:1.35rem; letter-spacing:0; margin-top:2rem; }
    .kicker { color:var(--coral); font:500 .76rem 'DM Mono', monospace; text-transform:uppercase; letter-spacing:.08em; }
    .dek { color:var(--muted); font-size:1.08rem; max-width:720px; line-height:1.5; }
    .rule { border-top:1px solid var(--line); margin:2rem 0; }
    [data-testid='stMetric'] { background:#fffdf8; border:1px solid var(--line); border-radius:4px; padding:1.15rem 1.25rem; min-height:125px; }
    [data-testid='stMetricLabel'] { color:var(--muted); font-size:.8rem; }
    [data-testid='stMetricValue'] { color:var(--ink); font-size:2rem; }
    [data-testid='stSidebar'] { background:var(--paper); }
    [data-testid='stSidebar'] * { color:#000000; }
    [data-testid='stSidebar'] [data-baseweb='select'] > div { background:#ffffff !important; border-color:var(--line) !important; }
    .note { color:var(--muted); font-size:.78rem; line-height:1.45; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def get_data():
    path = Path(__file__).parent / "data" / "processed" / "survey_2025_ai_explorer.csv"
    return add_clean_fields(load_results(path))


data = get_data()

st.markdown("<div class='kicker'>Week 01 / Stack Overflow Developer Survey 2025</div>", unsafe_allow_html=True)
st.title("AI adoption is rising. Confidence is not.")
st.markdown(
    "<p class='dek'>Explore how developers are using AI while deciding how much of its output deserves trust. Compare the adoption and accuracy gap across experience, roles, geographies, and learning status.</p>",
    unsafe_allow_html=True,
)
st.markdown("<div class='rule'></div>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### Slice the survey")
    statuses = sorted(data["MainBranch"].dropna().unique())
    selected_status = st.multiselect("Developer status", statuses, default=[])
    experience = st.multiselect("Experience", data["ExperienceGroup"].dropna().unique().tolist(), default=[])
    roles = sorted(data["DevType"].dropna().unique())
    selected_roles = st.multiselect("Developer role", roles, default=[])
    countries = sorted(data["Country"].dropna().unique())
    selected_countries = st.multiselect("Country", countries, default=[])
    usage = st.multiselect("AI usage", ["Current user", "Plans to use", "No current or planned use"], default=[])
    st.caption("Blank selections mean all available values. NA responses remain excluded from each question's denominator.")


filtered = data.copy()
for column, values in {
    "MainBranch": selected_status,
    "ExperienceGroup": experience,
    "DevType": selected_roles,
    "Country": selected_countries,
    "AIUsageGroup": usage,
}.items():
    if values:
        filtered = filtered[filtered[column].isin(values)]

st.caption(f"Showing {len(filtered):,} of {len(data):,} survey responses")
kpis = st.columns(4)
kpis[0].metric("Current AI adoption", f"{current_ai_adoption(filtered):.1%}")
kpis[1].metric("Trust AI accuracy", f"{accuracy_trust(filtered):.1%}")
kpis[2].metric("Distrust AI accuracy", f"{accuracy_distrust(filtered):.1%}")
kpis[3].metric("Adoption minus trust", f"{adoption_trust_gap(filtered):+.1%}")

st.markdown("## The adoption / trust split")
left, right = st.columns(2)
with left:
    usage_counts = filtered["AIUsageGroup"].value_counts().rename_axis("status").reset_index(name="responses")
    fig = px.bar(usage_counts, x="responses", y="status", orientation="h", color="status", text="responses",
                 color_discrete_map={"Current user":"#ef765e", "Plans to use":"#e8b84e", "No current or planned use":"#6d8e83", "Missing":"#c9c7bd"})
    fig.update_layout(title="How developers use AI today", showlegend=False, height=350, margin=dict(l=0,r=10,t=50,b=10), font=dict(color="#000000", family="Space Grotesk"), title_font=dict(color="#000000", family="Space Grotesk"), xaxis=dict(title_font=dict(color="#000000"), tickfont=dict(color="#000000")), yaxis=dict(title_font=dict(color="#000000"), tickfont=dict(color="#000000")), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
with right:
    trust = grouped_metric(filtered, "ExperienceGroup", accuracy_trust).rename(columns={"value":"trust"})
    distrust = grouped_metric(filtered, "ExperienceGroup", accuracy_distrust).rename(columns={"value":"distrust"})
    comparison = trust[["group","trust"]].merge(distrust[["group","distrust"]], on="group").melt("group", var_name="measure", value_name="share")
    comparison["measure"] = comparison["measure"].map({"trust":"Trust", "distrust":"Distrust"})
    fig = px.bar(comparison, x="group", y="share", color="measure", barmode="group", text_auto=".0%",
                 color_discrete_map={"Trust":"#6d8e83", "Distrust":"#ef765e"})
    fig.update_layout(title="Accuracy confidence by experience", yaxis_tickformat=".0%", height=350, margin=dict(l=0,r=10,t=50,b=10), font=dict(color="#000000", family="Space Grotesk"), title_font=dict(color="#000000", family="Space Grotesk"), xaxis=dict(title_font=dict(color="#000000"), tickfont=dict(color="#000000")), yaxis=dict(title_font=dict(color="#000000"), tickfont=dict(color="#000000")), legend=dict(font=dict(color="#000000")), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("## Who feels the gap most sharply?")
left, right = st.columns(2)
with left:
    by_status = grouped_metric(filtered, "MainBranch", current_ai_adoption).rename(columns={"value":"adoption"})
    status_trust = grouped_metric(filtered, "MainBranch", accuracy_trust).rename(columns={"value":"trust"})
    comparison = by_status[["group","adoption"]].merge(status_trust[["group","trust"]], on="group").melt("group", var_name="measure", value_name="share")
    comparison["measure"] = comparison["measure"].map({"adoption":"Current adoption", "trust":"Trust accuracy"})
    fig = px.bar(comparison, x="share", y="group", color="measure", barmode="group", orientation="h", text_auto=".0%",
                 color_discrete_map={"Current adoption":"#ef765e", "Trust accuracy":"#6d8e83"})
    fig.update_layout(title="Adoption and trust by developer status", xaxis_tickformat=".0%", height=440, margin=dict(l=0,r=10,t=50,b=10), font=dict(color="#000000", family="Space Grotesk"), title_font=dict(color="#000000", family="Space Grotesk"), xaxis=dict(title_font=dict(color="#000000"), tickfont=dict(color="#000000")), yaxis=dict(title_font=dict(color="#000000"), tickfont=dict(color="#000000")), legend=dict(font=dict(color="#000000")), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
with right:
    frustrations = frustration_shares(filtered).head(8).sort_values("share")
    fig = px.bar(frustrations, x="share", y="frustration", orientation="h", text_auto=".0%", color_discrete_sequence=["#e8b84e"])
    fig.update_layout(title="The problems AI users encounter", xaxis_tickformat=".0%", height=440, margin=dict(l=0,r=10,t=50,b=10), font=dict(color="#000000", family="Space Grotesk"), title_font=dict(color="#000000", family="Space Grotesk"), xaxis=dict(title_font=dict(color="#000000"), tickfont=dict(color="#000000")), yaxis=dict(title_font=dict(color="#000000"), tickfont=dict(color="#000000")), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("<div class='rule'></div><p class='note'>Source: Stack Exchange Survey archive, 2025. Percentages use valid responses for the relevant question. Multi-select frustration responses are counted once per respondent per selected option, so categories are not mutually exclusive. These descriptive associations do not establish causation.</p>", unsafe_allow_html=True)