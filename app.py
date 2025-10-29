import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="OT Asset Inventory & Risk Scoring", layout="wide")

st.title("🧠 OT Asset Inventory & Risk Scoring Tool")
st.write("This tool calculates risk scores for OT assets based on attributes like firmware age, protocol type, and open ports.")

uploaded_file = st.file_uploader("📂 Upload your asset inventory CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
else:
    st.info("Upload your CSV or use the sample data below.")
    df = pd.read_csv("assets_sample.csv")

df['Last_Patch_Date'] = pd.to_datetime(df['Last_Patch_Date'], errors='coerce')

def calculate_risk(row):
    score = 0
    years_old = (datetime.now() - row['Last_Patch_Date']).days / 365 if pd.notnull(row['Last_Patch_Date']) else 3
    score += 20 if years_old > 3 else 10 if years_old > 1 else 0
    ports = int(row['Open_Ports'])
    score += 20 if ports > 10 else 10 if ports >= 5 else 5
    if any(proto in str(row['Protocol']).lower() for proto in ['modbus', 'dnp3', 's7']):
        score += 15
    elif 'opc' in str(row['Protocol']).lower() or 'mqtt' in str(row['Protocol']).lower():
        score += 0
    else:
        score += 5
    zone_weight = {'L0':15, 'L1':15, 'L2':10, 'L3':10, 'L4':5, 'L5':5}
    score += zone_weight.get(row['Zone'], 5)
    crit_weight = {'High':20, 'Medium':10, 'Low':5}
    score += crit_weight.get(row['Criticality'], 5)
    return min(score, 100)

df['Risk_Score'] = df.apply(calculate_risk, axis=1)
df['Risk_Level'] = pd.cut(df['Risk_Score'], bins=[0,30,60,100], labels=['Low','Medium','High'])

zones = st.sidebar.multiselect("Filter by Zone", sorted(df['Zone'].unique()), default=list(df['Zone'].unique()))
vendors = st.sidebar.multiselect("Filter by Vendor", sorted(df['Vendor'].unique()), default=list(df['Vendor'].unique()))
risk_filter = st.sidebar.multiselect("Filter by Risk Level", ['Low','Medium','High'], default=['Low','Medium','High'])

filtered_df = df[(df['Zone'].isin(zones)) & (df['Vendor'].isin(vendors)) & (df['Risk_Level'].isin(risk_filter))]

col1, col2, col3 = st.columns(3)
col1.metric("Total Assets", len(filtered_df))
col2.metric("High Risk Assets", (filtered_df['Risk_Level'] == 'High').sum())
col3.metric("Average Risk Score", round(filtered_df['Risk_Score'].mean(), 1))

st.subheader("📊 Risk Distribution by Zone")
fig1 = px.box(filtered_df, x='Zone', y='Risk_Score', color='Zone', points='all')
st.plotly_chart(fig1, use_container_width=True)

st.subheader("🔥 Risk Level Breakdown")
fig2 = px.histogram(filtered_df, x='Risk_Level', color='Risk_Level', text_auto=True)
st.plotly_chart(fig2, use_container_width=True)

st.subheader("🔍 Detailed Asset Table")
st.dataframe(filtered_df.sort_values('Risk_Score', ascending=False), use_container_width=True)

st.download_button(
    label="📤 Download Risk Report (CSV)",
    data=filtered_df.to_csv(index=False),
    file_name="ot_asset_risk_report.csv",
    mime="text/csv"
)
