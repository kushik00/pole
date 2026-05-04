import streamlit as st
import rasterio
from datetime import datetime, timedelta

from src.demo import generate_demo_ndvi
from src.tracker import generate_demo_timeline, detect_drought_trend
from src.ndvi import calculate_ndvi, get_ndvi_stats, get_ndvi_status
from src.charts import plot_ndvi_map, plot_timeline, plot_ndvi_on_real_map


def render_sidebar() -> dict:
    """
    Рендерить бічну панель і повертає конфігурацію.

    Returns:
        Словник з налаштуваннями користувача
    """
    with st.sidebar:
        st.header("Налаштування")

        mode = st.radio(
            "Режим роботи",
            ["Демо (без реєстрації)", "Реальні дані (Copernicus)"]
        )

        username, password = "", ""
        if mode == "Реальні дані (Copernicus)":
            username = st.text_input("Логін Copernicus")
            password = st.text_input("Пароль Copernicus", type="password")

        st.divider()
        st.subheader("Регіон аналізу")
        lat  = st.slider("Широта",              44.0, 52.0, 49.0, 0.1)
        lon  = st.slider("Довгота",             22.0, 40.0, 32.0, 0.1)
        size = st.slider("Розмір (градуси)",    0.1,  2.0,  0.5,  0.1)

        st.divider()
        st.subheader("Період")
        start_date = st.date_input("Від", datetime.now() - timedelta(days=180))
        end_date   = st.date_input("До",  datetime.now())

    return {
        "mode":       mode,
        "username":   username,
        "password":   password,
        "lat":        lat,
        "lon":        lon,
        "size":       size,
        "start_date": start_date,
        "end_date":   end_date,
    }


def render_tabs(config: dict) -> None:
    """Рендерить три основні вкладки застосунку"""
    tab1, tab2, tab3 = st.tabs([
        "📡 Карта NDVI",
        "📈 Динаміка в часі",
        "📤 Завантажити знімок"
    ])

    with tab1:
        _render_map_tab(config)

    with tab2:
        _render_timeline_tab()

    with tab3:
        _render_upload_tab(config)


# ── Приватні функції вкладок ───────────────────────────────────────────────

def _render_map_tab(config):
    from streamlit_folium import st_folium

    st.subheader("Карта здоров'я рослин")

    if st.button("Аналізувати регіон", type="primary", use_container_width=True):
        with st.spinner("Отримуємо дані..."):
            ndvi = generate_demo_ndvi(
                config["lat"], config["lon"], config["size"],
                seed=int(config["lat"] * 10 + config["lon"])
            )

        stats = get_ndvi_stats(ndvi)
        status, _, icon = get_ndvi_status(stats["mean"])

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Середній NDVI",     f"{stats['mean']}")
        c2.metric("Статус поля",       f"{icon} {status}")
        c3.metric("Площа під стресом", f"{stats['stress_pct']}%")
        c4.metric("Здорова площа",     f"{stats['healthy_pct']}%")

        # Реальна карта замість пікселів
        m = plot_ndvi_on_real_map(
            ndvi,
            config["lat"],
            config["lon"],
            config["size"]
        )
        st_folium(m, width=None, height=550, returned_objects=[])

        # Легенда кольорів
        st.markdown("""
<div style='display:flex; gap:16px; padding:12px;
            background:#1e1e1e; border-radius:8px;
            margin-top:8px; flex-wrap:wrap;'>
    <div style='display:flex; align-items:center; gap:6px;'>
        <div style='width:18px; height:18px; background:#00008B;
                    border-radius:3px;'></div>
        <span style='color:white; font-size:13px;'>Вода</span>
    </div>
    <div style='display:flex; align-items:center; gap:6px;'>
        <div style='width:18px; height:18px; background:#8B0000;
                    border-radius:3px;'></div>
        <span style='color:white; font-size:13px;'>Критичний стрес</span>
    </div>
    <div style='display:flex; align-items:center; gap:6px;'>
        <div style='width:18px; height:18px; background:#FF4500;
                    border-radius:3px;'></div>
        <span style='color:white; font-size:13px;'>Помірний стрес</span>
    </div>
    <div style='display:flex; align-items:center; gap:6px;'>
        <div style='width:18px; height:18px; background:#FFD700;
                    border-radius:3px;'></div>
        <span style='color:white; font-size:13px;'>Легкий стрес</span>
    </div>
    <div style='display:flex; align-items:center; gap:6px;'>
        <div style='width:18px; height:18px; background:#90EE90;
                    border-radius:3px;'></div>
        <span style='color:white; font-size:13px;'>Норма</span>
    </div>
    <div style='display:flex; align-items:center; gap:6px;'>
        <div style='width:18px; height:18px; background:#006400;
                    border-radius:3px;'></div>
        <span style='color:white; font-size:13px;'>Відмінний стан</span>
    </div>
</div>
""", unsafe_allow_html=True)

    else:
        st.info("Вибери регіон на бічній панелі і натисни 'Аналізувати регіон'")

def _render_timeline_tab() -> None:
    st.subheader("Динаміка NDVI та виявлення посухи")

    if st.button("Показати динаміку", type="primary", use_container_width=True):
        with st.spinner("Аналізуємо тренд..."):
            df = generate_demo_timeline()

        drought, risk = detect_drought_trend(df)

        if drought and risk and risk > 50:
            st.error(
                f"🚨 ТРИВОГА: Виявлено стійкий тренд зниження NDVI! "
                f"Ризик втрати врожаю: {risk}%"
            )
        elif drought:
            st.warning(
                f"⚠️ Увага: NDVI знижується останні кілька тижнів. "
                f"Ризик: {risk}%"
            )
        else:
            st.success("✅ Поле у нормальному стані. Тривожного тренду немає.")

        st.plotly_chart(plot_timeline(df), use_container_width=True)

        with st.expander("Показати таблицю даних"):
            df_show = df.copy()
            df_show["date"]        = df_show["date"].dt.strftime("%d.%m.%Y")
            df_show["ndvi"]        = df_show["ndvi"].round(3)
            df_show["stress_area"] = df_show["stress_area"].round(1)
            df_show.columns        = ["Дата", "NDVI", "Площа стресу (%)"]
            st.dataframe(df_show, use_container_width=True, hide_index=True)
    else:
        st.info("Натисни 'Показати динаміку' щоб побачити графік змін NDVI")


def _render_upload_tab(config: dict) -> None:
    st.subheader("Завантаж власний супутниковий знімок")
    st.caption(
        "Завантаж два файли .tif з Copernicus: "
        "B04 (червоний канал) і B08 (інфрачервоний)"
    )

    col1, col2 = st.columns(2)
    with col1:
        red_file = st.file_uploader("Червоний канал (B04.tif)", type=["tif", "tiff"])
    with col2:
        nir_file = st.file_uploader("Інфрачервоний (B08.tif)",  type=["tif", "tiff"])

    if red_file and nir_file:
        with st.spinner("Розраховуємо NDVI..."):
            with rasterio.open(red_file) as r:
                red = r.read(1)
            with rasterio.open(nir_file) as n:
                nir = n.read(1)
            ndvi = calculate_ndvi(red, nir)

        stats  = get_ndvi_stats(ndvi)
        status, _, icon = get_ndvi_status(stats["mean"])

        c1, c2, c3 = st.columns(3)
        c1.metric("Середній NDVI",     f"{stats['mean']}")
        c2.metric("Статус",            f"{icon} {status}")
        c3.metric("Площа під стресом", f"{stats['stress_pct']}%")

        st.plotly_chart(
            plot_ndvi_map(ndvi, config["lat"], config["lon"]),
            use_container_width=True
        )
    else:
        st.info(
            "Знімки можна завантажити безкоштовно на "
            "dataspace.copernicus.eu після реєстрації"
        )