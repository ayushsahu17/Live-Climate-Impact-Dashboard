import sys
from pathlib import Path

# Let Python find the src/ folder when Streamlit runs this file
sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
from dashboard import render_dashboard

st.set_page_config(page_title="Climate Impact Dashboard", layout="wide")
st.title("Live Climate Impact Dashboard")
st.caption("Weather and air quality from Open-Meteo, stored in MySQL")

render_dashboard()