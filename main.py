import streamlit as st
from src.ui import render_sidebar, render_tabs

st.set_page_config(
    page_title="Детектор посухи",
    page_icon="🌾",
    layout="wide"
)

st.title("🌾 ШІ-детектор ранньої посухи")
st.caption("Аналіз здоров'я рослин по супутникових даних NASA / Copernicus")

config = render_sidebar()
render_tabs(config)

st.divider()
st.caption(
    "Дані: Copernicus Sentinel-2 / NASA MODIS  |  "
    "Метод: NDVI (Normalized Difference Vegetation Index)  |  "
    "Розроблено для раннього виявлення посухи"
)