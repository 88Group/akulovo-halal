from __future__ import annotations

import sys
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import load_settings
from src.models import CardValidationError
from src.utils import OUTPUT_DIR, exit_with_error, load_card, write_json


GEOCODER_URL = "https://geocode-maps.yandex.ru/1.x/"


def geocode_address(api_key: str, address: str) -> dict[str, Any]:
    try:
        import requests
    except ImportError as error:
        raise CardValidationError(
            "Не установлен пакет requests. Выполните: pip install -r requirements.txt"
        ) from error

    response = requests.get(
        GEOCODER_URL,
        params={
            "apikey": api_key,
            "geocode": address,
            "format": "json",
            "lang": "ru_RU",
            "results": 1,
        },
        timeout=20,
    )
    response.raise_for_status()
    payload = response.json()
    feature_members = (
        payload.get("response", {})
        .get("GeoObjectCollection", {})
        .get("featureMember", [])
    )
    if not feature_members:
        raise CardValidationError("Геокодер не вернул координаты для адреса.")

    geo_object = feature_members[0]["GeoObject"]
    lon, lat = geo_object["Point"]["pos"].split()
    return {
        "lat": float(lat),
        "lon": float(lon),
        "precision": geo_object.get("metaDataProperty", {})
        .get("GeocoderMetaData", {})
        .get("precision", ""),
        "formatted_address": geo_object.get("metaDataProperty", {})
        .get("GeocoderMetaData", {})
        .get("text", ""),
    }


def main() -> int:
    try:
        card = load_card()
        settings = load_settings(PROJECT_ROOT)

        if not settings.yandex_geocoder_api_key:
            print("YANDEX_GEOCODER_API_KEY не найден. Геокодирование пропущено.")
            card["geocoding_status"] = "skipped_no_api_key"
            write_json(OUTPUT_DIR / "geocoded_card.json", card)
            return 0

        card["coordinates"] = geocode_address(
            settings.yandex_geocoder_api_key,
            card["address"],
        )
        card["geocoding_status"] = "ok"
        write_json(OUTPUT_DIR / "geocoded_card.json", card)
        print("Готово: output/geocoded_card.json")
        return 0
    except (CardValidationError, OSError) as error:
        return exit_with_error(error)


if __name__ == "__main__":
    raise SystemExit(main())
