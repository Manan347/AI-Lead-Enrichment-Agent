
import streamlit as st
import pandas as pd
import json
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="AI Lead Enrichment Agent",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
JSON_FILE = BASE_DIR / "output" / "enriched_leads.json"

st.title("🤖 AI Lead Enrichment Agent")
st.caption("AI-powered company research and lead scoring dashboard")

if not JSON_FILE.exists():
    st.error("Enriched leads file not found. Run python main.py first.")
    st.stop()

with open(JSON_FILE, "r", encoding="utf-8") as file:
    leads = json.load(file)

if not leads:
    st.warning("No enriched leads available.")
    st.stop()

df = pd.DataFrame(leads)

# Dashboard metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Companies", len(df))
col2.metric(
    "High Potential",
    int((df["lead_quality"] == "High Potential").sum())
)
col3.metric(
    "Medium Potential",
    int((df["lead_quality"] == "Medium Potential").sum())
)
col4.metric(
    "Average Lead Score",
    f"{df['lead_score'].mean():.1f}/100"
)

st.divider()

# Company table
st.subheader("📊 Enriched Companies")

display_columns = [
    "company_name",
    "industry",
    "lead_score",
    "lead_quality",
    "confidence_score"
]

st.dataframe(
    df[display_columns],
    use_container_width=True,
    hide_index=True
)

# Lead score chart
st.subheader("📈 Lead Score Analysis")

chart_data = df[["company_name", "lead_score"]].set_index(
    "company_name"
)

st.bar_chart(chart_data)

# Company details
st.subheader("🏢 Company Details")

selected_company = st.selectbox(
    "Select a company",
    df["company_name"].tolist()
)

company = next(
    lead for lead in leads
    if lead["company_name"] == selected_company
)

st.write("###", company["company_name"])

st.write("**Website:**", company.get("website"))
st.write("**Description:**", company.get("description"))
st.write("**Industry:**", company.get("industry"))
st.write("**Location:**", company.get("location"))
st.write("**Services:**", company.get("services"))

st.write("**Target Audience:**")
st.write(company.get("target_audience", []))

st.write("**Contact Emails:**")
st.write(company.get("contact_emails", []))

st.write("**Team Members:**")
st.json(company.get("team_members", []))

st.write("**Evidence URLs:**")
for url in company.get("evidence_urls", []):
    st.write(url)

st.write("**Lead Score:**", company.get("lead_score"))
st.write("**Lead Quality:**", company.get("lead_quality"))

if company.get("score_breakdown"):
    st.write("**Score Breakdown:**")
    st.json(company["score_breakdown"])

st.divider()

# Download enriched data
st.subheader("⬇️ Export Data")

st.download_button(
    "Download JSON",
    data=json.dumps(leads, indent=4, ensure_ascii=False),
    file_name="enriched_leads.json",
    mime="application/json"
)

st.download_button(
    "Download CSV",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="enriched_leads.csv",
    mime="text/csv"
)
