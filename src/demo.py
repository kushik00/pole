import numpy as np
from scipy.ndimage import gaussian_filter


def generate_demo_ndvi(lat, lon, size, seed=42):
    np.random.seed(seed)
    rows, cols = 300, 300

    # Різні типи полів з різними базовими значеннями
    base = np.zeros((rows, cols))

    # Ділимо карту на зони як реальні поля
    # Ліва третина — здорові поля
    base[:, :100] = np.random.normal(0.7, 0.05, (rows, 100))

    # Центр — помірний стрес
    base[:, 100:200] = np.random.normal(0.4, 0.06, (rows, 100))

    # Права третина — критичний стрес або посуха
    base[:, 200:] = np.random.normal(0.2, 0.07, (rows, 100))

    # Верхня смуга — відмінний стан
    base[:60, :] = np.random.normal(0.75, 0.04, (60, cols))

    # Нижня смуга — легкий стрес
    base[240:, :] = np.random.normal(0.35, 0.05, (60, cols))

    # Додаємо випадкові поля різного стану
    y, x = np.ogrid[:rows, :cols]

    # Пляма 1 — дуже погана зона (посуха)
    cx1, cy1 = 80, 60
    mask1 = (x - cx1)**2 + (y - cy1)**2 < 2500
    base[mask1] = np.random.normal(0.1, 0.04, base[mask1].shape)

    # Пляма 2 — середній стрес
    cx2, cy2 = 220, 180
    mask2 = (x - cx2)**2 + (y - cy2)**2 < 3000
    base[mask2] = np.random.normal(0.32, 0.05, base[mask2].shape)

    # Пляма 3 — здорова зона серед стресу
    cx3, cy3 = 250, 80
    mask3 = (x - cx3)**2 + (y - cy3)**2 < 1500
    base[mask3] = np.random.normal(0.68, 0.04, base[mask3].shape)

    # Річка — дуже низький NDVI (вода)
    river_width = 6
    for i in range(cols):
        river_y = int(150 + 30 * np.sin(i / 40))
        if 0 <= river_y < rows:
            base[river_y:river_y + river_width, i] = np.random.normal(-0.1, 0.03, river_width)

    # Дорога — низький NDVI
    base[148:152, :] = np.random.normal(0.05, 0.02, (4, cols))

    # Згладжуємо щоб виглядало природно
    base = gaussian_filter(base, sigma=4)

    return np.clip(base, -0.2, 0.9)