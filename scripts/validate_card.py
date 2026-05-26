from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.models import BusinessPoint, CardValidationError
from src.utils import exit_with_error, load_points_csv


def main() -> int:
    try:
        rows = load_points_csv()
        for index, row in enumerate(rows, start=1):
            BusinessPoint.from_csv_row(row)
            print(f"Строка {index}: OK")
        print("Проверка завершена: обязательные поля, телефон и адрес валидны.")
        return 0
    except CardValidationError as error:
        return exit_with_error(error)


if __name__ == "__main__":
    raise SystemExit(main())
