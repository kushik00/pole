import numpy as np
import rasterio
from pathlib import Path


def calculate_ndvi(red: np.ndarray, nir: np.ndarray) -> np.ndarray:
    """
    Розраховує NDVI з двох масивів.

    Args:
        red: червоний канал (B04 у Sentinel-2)
        nir: інфрачервоний канал (B08 у Sentinel-2)

    Returns:
        Масив NDVI від -1 до 1
    """
    red = red.astype(float)
    nir = nir.astype(float)
    ndvi = (nir - red) / (nir + red + 1e-8)
    return np.clip(ndvi, -1, 1)


def load_ndvi_from_files(red_path: str, nir_path: str) -> tuple:
    """
    Завантажує канали з tif файлів і розраховує NDVI.

    Args:
        red_path: шлях до B04.tif
        nir_path: шлях до B08.tif

    Returns:
        (ndvi_array, rasterio_profile)
    """
    with rasterio.open(red_path) as r:
        red = r.read(1)
        profile = r.profile

    with rasterio.open(nir_path) as n:
        nir = n.read(1)

    ndvi = calculate_ndvi(red, nir)
    return ndvi, profile


def save_ndvi(ndvi: np.ndarray, profile: dict, output_path: str) -> None:
    """Зберігає NDVI у tif файл"""
    profile.update(dtype=rasterio.float32, count=1)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(ndvi.astype(rasterio.float32), 1)


def get_ndvi_stats(ndvi: np.ndarray) -> dict:
    """
    Розраховує статистику по NDVI масиву.

    Returns:
        Словник зі статистикою
    """
    return {
        "mean":         round(float(ndvi.mean()), 3),
        "min":          round(float(ndvi.min()), 3),
        "max":          round(float(ndvi.max()), 3),
        "stress_pct":   round(float((ndvi < 0.3).sum() / ndvi.size * 100), 1),
        "healthy_pct":  round(float((ndvi >= 0.5).sum() / ndvi.size * 100), 1),
    }


def get_ndvi_status(mean_ndvi: float) -> tuple:
    """
    Визначає статус поля по середньому NDVI.

    Returns:
        (назва статусу, hex колір, emoji)
    """
    if mean_ndvi >= 0.6:
        return "Відмінний стан", "#2E7D32", "✅"
    elif mean_ndvi >= 0.45:
        return "Норма",          "#558B2F", "🟢"
    elif mean_ndvi >= 0.3:
        return "Легкий стрес",  "#F9A825", "🟡"
    elif mean_ndvi >= 0.15:
        return "Помірна посуха", "#E65100", "🟠"
    else:
        return "Критична посуха", "#B71C1C", "🔴"