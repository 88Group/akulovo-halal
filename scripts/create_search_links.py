from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import quote


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.models import CardValidationError
from src.utils import OUTPUT_DIR, exit_with_error, load_card, write_text


def maps_url(query: str) -> str:
    return f"https://yandex.ru/maps/?text={quote(query)}"


def build_links(card: dict) -> str:
    city = card.get("city") or "Кубинка"
    return f"""# Ссылки для проверки точки

## Поиск по названию

{maps_url(card["name"])}

## Поиск по адресу

{maps_url(card["address"])}

## Поиск по телефону

{maps_url(card["phone"])}

## Коммерческие запросы

{maps_url(f"бараны {city}")}

{maps_url(f"бараны для Курбана {city}")}
"""


def main() -> int:
    try:
        card = load_card()
        write_text(OUTPUT_DIR / "search_links.md", build_links(card))
        print("Готово: output/search_links.md")
        return 0
    except CardValidationError as error:
        return exit_with_error(error)


if __name__ == "__main__":
    raise SystemExit(main())
