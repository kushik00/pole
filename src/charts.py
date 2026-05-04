import numpy as np
import pandas as pd
import plotly.graph_objects as go
import folium
from folium.plugins import HeatMap


NDVI_COLORSCALE = [
    [0.0,  "#8B0000"],
    [0.25, "#FF4500"],
    [0.45, "#FFD700"],
    [0.65, "#90EE90"],
    [1.0,  "#006400"]
]


def plot_ndvi_on_real_map(ndvi: np.ndarray, lat: float, lon: float, size: float):
    m = folium.Map(
        location=[lat, lon],
        zoom_start=11,
        tiles=None
    )

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="Супутник",
        overlay=False,
        control=True
    ).add_to(m)

    def ndvi_to_color(val):
        if val < -0.05:
            return "#0000CD", 0.65  # синій — вода
        elif val < 0.1:
            return "#696969", 0.60  # сірий — голий ґрунт
        elif val < 0.2:
            return "#8B0000", 0.70  # темно-червоний — критичний стрес
        elif val < 0.3:
            return "#FF2400", 0.65  # червоний — сильний стрес
        elif val < 0.4:
            return "#FF6600", 0.60  # помаранчевий — помірний стрес
        elif val < 0.5:
            return "#FFD700", 0.55  # жовтий — легкий стрес
        elif val < 0.6:
            return "#ADFF2F", 0.50  # жовто-зелений — задовільно
        elif val < 0.7:
            return "#32CD32", 0.45  # зелений — норма
        else:
            return "#006400", 0.45  # темно-зелений — відмінний стан

    rows, cols = ndvi.shape
    step = 6
    pixel_h = size / rows * step
    pixel_w = size / cols * step

    for i in range(0, rows, step):
        for j in range(0, cols, step):
            val = float(ndvi[i, j])
            color, opacity = ndvi_to_color(val)

            pixel_lat = lat + (size / 2) - (i / rows) * size
            pixel_lon = lon - (size / 2) + (j / cols) * size

            folium.Rectangle(
                bounds=[
                    [pixel_lat - pixel_h, pixel_lon],
                    [pixel_lat,           pixel_lon + pixel_w]
                ],
                color=None,
                fill=True,
                fill_color=color,
                fill_opacity=opacity,
                weight=0
            ).add_to(m)

    folium.Rectangle(
        bounds=[
            [lat - size/2, lon - size/2],
            [lat + size/2, lon + size/2]
        ],
        color="#ffffff",
        weight=2,
        fill=False,
        tooltip="Аналізований регіон"
    ).add_to(m)

    folium.Marker(
        location=[lat, lon],
        tooltip=f"Центр: {lat:.2f}°N, {lon:.2f}°E",
        icon=folium.Icon(color="green", icon="leaf", prefix="fa")
    ).add_to(m)

    return m

def plot_ndvi_map(ndvi, lat, lon):
    """Стара функція — залишаємо для вкладки завантаження"""
    fig = go.Figure(go.Heatmap(
        z=ndvi,
        colorscale=NDVI_COLORSCALE,
        zmin=-0.2,
        zmax=0.9,
        zsmooth="best",
        colorbar=dict(
            title="NDVI",
            tickvals=[-0.2, 0.0, 0.2, 0.4, 0.6, 0.8],
            ticktext=[
                "Вода / -0.2",
                "Ґрунт / 0.0",
                "Стрес / 0.2",
                "Норма / 0.4",
                "Добре / 0.6",
                "Відмінно / 0.8"
            ]
        )
    ))
    fig.update_layout(
        title=f"NDVI карта — регіон ({lat:.1f}°N, {lon:.1f}°E)",
        xaxis_title="Захід → Схід",
        yaxis_title="Південь → Північ",
        height=600,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def plot_timeline(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()

    zones = [
        (0.6, 1.0,  "rgba(46,125,50,0.08)",  "Відмінний стан"),
        (0.45, 0.6, "rgba(104,159,56,0.08)", "Норма"),
        (0.3, 0.45, "rgba(249,168,37,0.08)", "Легкий стрес"),
        (0.0, 0.3,  "rgba(183,28,28,0.08)",  "Посуха"),
    ]
    for y0, y1, color, label in zones:
        fig.add_hrect(
            y0=y0, y1=y1,
            fillcolor=color,
            line_width=0,
            annotation_text=label,
            annotation_position="right"
        )

    fig.add_trace(go.Scatter(
        x=df["date"],
        y=df["ndvi"],
        mode="lines+markers",
        name="NDVI",
        line=dict(color="#2E7D32", width=2.5),
        marker=dict(size=7)
    ))

    fig.add_hline(
        y=0.3,
        line_dash="dash",
        line_color="red",
        annotation_text="Межа тривоги (0.3)"
    )

    fig.update_layout(
        title="Динаміка NDVI за останні 6 місяців",
        xaxis_title="Дата",
        yaxis_title="Індекс NDVI",
        yaxis=dict(range=[-0.1, 0.9]),
        height=380,
        margin=dict(l=20, r=20, t=50, b=20),
        showlegend=False
    )
    return fig