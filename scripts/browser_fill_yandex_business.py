from __future__ import annotations

import logging
import re
import sys
from pathlib import Path
from typing import Callable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import load_settings
from src.models import CardValidationError
from src.utils import LOGS_DIR, exit_with_error, load_card


BUSINESS_URL = "https://business.yandex.ru/"
SCREENSHOT_PATH = LOGS_DIR / "fill_error_screenshot.png"
HTML_PATH = LOGS_DIR / "fill_error_page.html"
LOG_PATH = LOGS_DIR / "browser_fill.log"


def setup_logging() -> None:
    LOGS_DIR.mkdir(exist_ok=True)
    logging.basicConfig(
        filename=LOG_PATH,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        encoding="utf-8",
    )


def save_debug_artifacts(page, field_name: str) -> None:
    LOGS_DIR.mkdir(exist_ok=True)
    page.screenshot(path=str(SCREENSHOT_PATH), full_page=True)
    HTML_PATH.write_text(page.content(), encoding="utf-8")
    message = (
        f'Не удалось найти поле "{field_name}". Возможно, Яндекс изменил интерфейс.\n'
        f"Скриншот сохранён в {SCREENSHOT_PATH}\n"
        f"HTML сохранён в {HTML_PATH}\n"
        "Заполните поле вручную и продолжайте."
    )
    logging.warning(message)
    print(message)


def try_action(field_name: str, actions: list[Callable[[], None]]) -> bool:
    for action in actions:
        try:
            action()
            logging.info("Поле заполнено: %s", field_name)
            print(f"Заполнено: {field_name}")
            return True
        except Exception as error:
            logging.debug("Не подошёл селектор для %s: %s", field_name, error)
    return False


def fill_text_field(page, field_name: str, value: str, names: list[str]) -> None:
    actions: list[Callable[[], None]] = []
    for name in names:
        actions.extend(
            [
                lambda n=name: page.get_by_placeholder(n).first.fill(value, timeout=3000),
                lambda n=name: page.get_by_label(n).first.fill(value, timeout=3000),
                lambda n=name: page.get_by_role("textbox", name=re.compile(n, re.I)).first.fill(
                    value,
                    timeout=3000,
                ),
                lambda n=name: page.locator(
                    f'input[aria-label*="{n}" i], textarea[aria-label*="{n}" i]'
                ).first.fill(value, timeout=3000),
            ]
        )

    if not try_action(field_name, actions):
        save_debug_artifacts(page, field_name)
        input(f'Заполните поле "{field_name}" вручную и нажмите Enter...')


def click_add_company(page) -> None:
    actions: list[Callable[[], None]] = [
        lambda: page.get_by_role("button", name=re.compile("Добавить", re.I)).first.click(
            timeout=5000
        ),
        lambda: page.get_by_text(re.compile("Добавить компанию", re.I)).first.click(
            timeout=5000
        ),
        lambda: page.get_by_text(re.compile("Добавить организацию", re.I)).first.click(
            timeout=5000
        ),
    ]
    if not try_action("Добавить компанию", actions):
        save_debug_artifacts(page, "Добавить компанию")
        input('Откройте форму "Добавить компанию" вручную и нажмите Enter...')


def fill_business_form(page, card: dict) -> None:
    click_add_company(page)
    page.wait_for_timeout(1500)

    fill_text_field(page, "Название", card["name"], ["Название", "Название компании"])
    fill_text_field(page, "Категория", card["category"], ["Категория", "Вид деятельности"])
    fill_text_field(page, "Адрес", card["address"], ["Адрес", "Где находится"])
    fill_text_field(page, "Телефон", card["phone"], ["Телефон", "Номер телефона"])
    fill_text_field(page, "График", card["work_hours"], ["График", "Время работы", "Часы работы"])
    fill_text_field(page, "Описание", card["description"], ["Описание", "О компании"])


def run_browser(card: dict) -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise CardValidationError(
            "Не установлен Playwright. Выполните: pip install -r requirements.txt "
            "и playwright install chromium."
        ) from error

    settings = load_settings(PROJECT_ROOT)
    setup_logging()
    logging.info("Старт заполнения Яндекс Бизнес")

    with sync_playwright() as playwright:
        if settings.chrome_user_data_dir:
            context = playwright.chromium.launch_persistent_context(
                user_data_dir=settings.chrome_user_data_dir,
                headless=settings.headless,
                slow_mo=settings.slow_mo_ms,
                timeout=settings.browser_timeout_ms,
                args=[f"--profile-directory={settings.chrome_profile}"],
            )
            page = context.pages[0] if context.pages else context.new_page()
            close = context.close
        else:
            browser = playwright.chromium.launch(
                headless=settings.headless,
                slow_mo=settings.slow_mo_ms,
                timeout=settings.browser_timeout_ms,
            )
            context = browser.new_context()
            page = context.new_page()
            close = browser.close

        try:
            page.goto(BUSINESS_URL, wait_until="domcontentloaded", timeout=settings.browser_timeout_ms)
            print(
                "Если Яндекс просит вход, войдите вручную. "
                "После входа нажмите Enter в терминале."
            )
            input()

            fill_business_form(page, card)

            if settings.stop_before_submit:
                print("STOP_BEFORE_SUBMIT=true. Финальная отправка отключена.")
                print("Проверьте карточку в браузере и отправьте вручную.")
                input("Нажмите Enter, когда закончите...")
            else:
                print("Автоматическая отправка запрещена правилами проекта.")
                input("Нажмите Enter, когда закончите...")

            logging.info("Скрипт остановлен перед финальной отправкой")
            return 0
        finally:
            close()


def main() -> int:
    try:
        return run_browser(load_card())
    except (CardValidationError, OSError) as error:
        return exit_with_error(error)


if __name__ == "__main__":
    raise SystemExit(main())
