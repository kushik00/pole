import requests
import os

USERNAME = os.getenv("COPERNICUS_USER", "")
PASSWORD = os.getenv("COPERNICUS_PASS", "")


def get_access_token() -> str:
    """Отримує токен доступу до Copernicus API"""
    url = (
        "https://identity.dataspace.copernicus.eu"
        "/auth/realms/CDSE/protocol/openid-connect/token"
    )
    response = requests.post(url, data={
        "client_id": "cdse-public",
        "grant_type": "password",
        "username": USERNAME,
        "password": PASSWORD
    })
    response.raise_for_status()
    return response.json()["access_token"]


def search_images(
    token: str,
    start_date: str,
    end_date: str,
    region: str,
    max_cloud: float = 20.0,
    limit: int = 5
) -> list:
    """
    Шукає знімки Sentinel-2 для заданого регіону і дат.

    Args:
        token: токен доступу
        start_date: початок у форматі YYYY-MM-DD
        end_date: кінець у форматі YYYY-MM-DD
        region: полігон у форматі WKT
        max_cloud: максимальна хмарність у %
        limit: кількість результатів

    Returns:
        Список знайдених знімків
    """
    url = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
    params = {
        "$filter": (
            f"Collection/Name eq 'SENTINEL-2' "
            f"and ContentDate/Start gt {start_date}T00:00:00.000Z "
            f"and ContentDate/Start lt {end_date}T00:00:00.000Z "
            f"and OData.CSC.Intersects(area=geography'SRID=4326;{region}') "
            f"and Attributes/OData.CSC.DoubleAttribute/any("
            f"att:att/Name eq 'cloudCover' "
            f"and att/OData.CSC.DoubleAttribute/Value lt {max_cloud})"
        ),
        "$orderby": "ContentDate/Start desc",
        "$top": limit
    }
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, params=params, headers=headers)
    response.raise_for_status()
    return response.json().get("value", [])


def build_region_polygon(lat: float, lon: float, size: float) -> str:
    """
    Будує WKT полігон навколо точки.

    Args:
        lat: широта центру
        lon: довгота центру
        size: розмір квадрату в градусах

    Returns:
        WKT рядок полігону
    """
    half = size / 2
    return (
        f"POLYGON(("
        f"{lon-half} {lat-half},"
        f"{lon+half} {lat-half},"
        f"{lon+half} {lat+half},"
        f"{lon-half} {lat+half},"
        f"{lon-half} {lat-half}"
        f"))"
    )