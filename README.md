# 🧠 OT Asset Inventory & Risk Scoring Tool

This Streamlit app automates risk scoring for OT assets based on parameters such as firmware age, open ports, and criticality.

## 🚀 Features
- Upload or use sample asset inventory CSV
- Calculates custom risk score (0–100)
- Filters by Zone, Vendor, or Risk Level
- Visualizes risk with Plotly charts
- Exports CSV reports

## 🧰 Tech Stack
- Python
- Streamlit
- Plotly
- Pandas

## ▶️ Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 🌐 Deploy on Streamlit Cloud
1. Push repo to GitHub.
2. Go to https://streamlit.io/cloud
3. Deploy and select app.py as entry point.
