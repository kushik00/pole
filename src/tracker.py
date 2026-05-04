import numpy as np
import pandas as pd
from datetime import datetime
from src.ndvi import get_ndvi_stats
import rasterio


def generate_demo_timeline():
    dates = pd.date_range(end=datetime.now(), periods=12, freq="2W")
    records = []

    # Починаємо з хорошого стану і поступово погіршуємо
    ndvi_values = [
        0.72, 0.70, 0.68, 0.66,   # норма — перші 4 записи
        0.61, 0.55, 0.47, 0.39,   # починається стрес
        0.31, 0.24, 0.18, 0.14    # критична посуха
    ]

    stress_values = [
        2.0,  3.0,  4.0,  5.5,
        9.0,  15.0, 24.0, 35.0,
        48.0, 61.0, 73.0, 82.0
    ]

    for i, d in enumerate(dates):
        # Додаємо невеликий шум щоб виглядало реально
        noise = float(np.random.normal(0, 0.008))
        records.append({
            "date":        d,
            "ndvi":        round(float(np.clip(ndvi_values[i] + noise, 0.05, 0.9)), 3),
            "stress_area": round(stress_values[i] + float(np.random.normal(0, 1.5)), 1)
        })

    return pd.DataFrame(records)


def build_timeline_from_files(file_pairs: list) -> pd.DataFrame:
    """
    Будує таймлайн з реальних пар файлів.

    Args:
        file_pairs: список словників
            [{"date": "2023-06-01", "red": "B04.tif", "nir": "B08.tif"}, ...]

    Returns:
        DataFrame з датами та статистикою NDVI
    """
    from src.ndvi import calculate_ndvi
    records = []

    for pair in file_pairs:
        with rasterio.open(pair["red"]) as r:
            red = r.read(1)
        with rasterio.open(pair["nir"]) as n:
            nir = n.read(1)

        ndvi  = calculate_ndvi(red, nir)
        stats = get_ndvi_stats(ndvi)
        stats["date"] = pd.to_datetime(pair["date"])
        records.append(stats)

    return pd.DataFrame(records).sort_values("date").reset_index(drop=True)


def detect_drought_trend(df: pd.DataFrame) -> tuple:
    """
    Виявляє тривожний тренд зниження NDVI.

    Args:
        df: DataFrame з колонкою 'ndvi'

    Returns:
        (is_drought: bool, risk_percent: int)
    """
    recent = df.tail(4)["ndvi"].values

    if len(recent) < 3:
        return False, 0

    drops      = sum(1 for i in range(len(recent) - 1) if recent[i] > recent[i + 1])
    total_drop = float(recent[0] - recent[-1])

    if drops >= 3 and total_drop > 0.08:
        return True, min(int(total_drop * 300), 95)
    elif drops >= 2 and total_drop > 0.04:
        return True, min(int(total_drop * 200), 60)
    else:
        return False, 10