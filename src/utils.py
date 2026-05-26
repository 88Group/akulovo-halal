from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from src.models import CardValidationError


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
LOGS_DIR = PROJECT_ROOT / "logs"
POINTS_CSV = DATA_DIR / "points.csv"
CARD_JSON = OUTPUT_DIR / "yandex_business_card.json"


def ensure_runtime_dirs() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    LOGS_DIR.mkdir(exist_ok=True)


def load_points_csv(path: Path = POINTS_CSV) -> list[dict[str, str]]:
    if not path.exists():
        raise CardValidationError(
            "Файл data/points.csv не найден. Создайте файл по примеру из README."
        )

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise CardValidationError("Файл data/points.csv пуст. Добавьте минимум одну строку.")

    return rows


def write_json(path: Path, data: dict[str, Any]) -> None:
    ensure_runtime_dirs()
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_text(path: Path, text: str) -> None:
    ensure_runtime_dirs()
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def load_card(path: Path = CARD_JSON) -> dict[str, Any]:
    if not path.exists():
        raise CardValidationError(
            "Файл output/yandex_business_card.json не найден. "
            "Сначала запустите python scripts/generate_card.py."
        )

    return json.loads(path.read_text(encoding="utf-8"))


def exit_with_error(error: Exception) -> int:
    print(str(error))
    return 1
