from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.models import BusinessPoint, CardValidationError
from src.text_templates import (
    build_operator_instruction,
    build_telegram_post,
    build_whatsapp_post,
)
from src.utils import OUTPUT_DIR, exit_with_error, load_points_csv, write_json, write_text


def _slug(value: str, index: int) -> str:
    slug = re.sub(r"[^a-zA-Z0-9а-яА-ЯёЁ]+", "-", value.lower()).strip("-")
    return slug or f"point-{index:03d}"


def write_default_outputs(card: dict) -> None:
    write_json(OUTPUT_DIR / "yandex_business_card.json", card)
    write_text(OUTPUT_DIR / "operator_instruction.md", build_operator_instruction(card))
    write_text(OUTPUT_DIR / "whatsapp_post.txt", build_whatsapp_post(card))
    write_text(OUTPUT_DIR / "telegram_post.txt", build_telegram_post(card))


def generate_cards(use_all_rows: bool) -> int:
    rows = load_points_csv()
    cards = [BusinessPoint.from_csv_row(row).to_yandex_card() for row in rows]

    write_default_outputs(cards[0])

    if use_all_rows:
        cards_dir = OUTPUT_DIR / "cards"
        cards_dir.mkdir(exist_ok=True)
        for index, card in enumerate(cards, start=1):
            write_json(cards_dir / f"{index:03d}-{_slug(card['short_name'], index)}.json", card)

    print("Готово: output/yandex_business_card.json")
    print("Готово: output/operator_instruction.md")
    print("Готово: output/whatsapp_post.txt")
    print("Готово: output/telegram_post.txt")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Создать карточку Яндекс Бизнес из CSV.")
    parser.add_argument(
        "--all",
        action="store_true",
        help="Дополнительно сохранить JSON для всех строк CSV в output/cards/.",
    )
    args = parser.parse_args()

    try:
        return generate_cards(use_all_rows=args.all)
    except CardValidationError as error:
        return exit_with_error(error)


if __name__ == "__main__":
    raise SystemExit(main())
