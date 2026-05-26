from __future__ import annotations

from dataclasses import dataclass

from src.text_templates import SEASONAL_NOTE


REQUIRED_FIELDS = (
    "name",
    "city",
    "address",
    "phone",
    "category",
    "work_hours",
    "description",
)

FIELD_HINTS = {
    "name": "Укажите название точки для карточки Яндекс Бизнес.",
    "city": "Укажите город или населённый пункт рядом с точкой.",
    "address": "Укажите реальный адрес точки, куда может приехать клиент.",
    "phone": "Не указан телефон. Для подтверждения карточки нужен рабочий номер.",
    "category": "Укажите основную категорию организации.",
    "work_hours": "Укажите честный график работы.",
    "description": "Добавьте описание, которое не вводит клиента в заблуждение.",
}


class CardValidationError(ValueError):
    pass


def normalize_text(value: object) -> str:
    return " ".join(str(value or "").strip().split())


def normalize_phone(value: object) -> str:
    raw = normalize_text(value)
    digits = "".join(char for char in raw if char.isdigit())

    if not raw:
        raise CardValidationError(
            "Не указан телефон. Для подтверждения карточки нужен рабочий номер."
        )

    if not raw.startswith("+7") or not digits.startswith("7") or len(digits) != 11:
        raise CardValidationError(
            "Ошибка: телефон должен начинаться с +7 и содержать 11 цифр. "
            "Пример: +7 999 123-45-67."
        )

    return f"+{digits}"


def normalize_whatsapp(value: object, phone: str) -> str:
    raw = normalize_text(value)
    phone_digits = "".join(char for char in phone if char.isdigit())

    if not raw:
        return f"https://wa.me/{phone_digits}"

    if raw.startswith("https://wa.me/"):
        digits = "".join(char for char in raw if char.isdigit())
        if len(digits) == 11 and digits.startswith("7"):
            return f"https://wa.me/{digits}"

    return raw


def parse_bool(value: object) -> bool:
    return normalize_text(value).lower() in {"1", "true", "yes", "y", "да", "д"}


def split_extra_categories(value: object) -> list[str]:
    raw = normalize_text(value)
    if not raw:
        return []
    return [part.strip() for part in raw.split(";") if part.strip()]


def validate_required(row: dict[str, object]) -> None:
    for field in REQUIRED_FIELDS:
        if not normalize_text(row.get(field)):
            hint = FIELD_HINTS.get(field, "Заполните обязательное поле.")
            raise CardValidationError(f"Ошибка: не заполнено поле {field}.\n{hint}")


def validate_address(address: str) -> str:
    normalized = normalize_text(address)
    low = normalized.lower()
    bad_exact = {"кубинка", "около рынка", "рядом с дорогой", "по звонку"}
    bad_fragments = ("уточнить", "без адреса", "по договоренности")

    if not normalized:
        raise CardValidationError(
            "Не указан точный адрес. Яндекс может отклонить карточку без реального адреса."
        )

    if low in bad_exact or any(fragment in low for fragment in bad_fragments):
        raise CardValidationError(
            "Не указан точный адрес. Яндекс может отклонить карточку без реального адреса."
        )

    if len(normalized) < 20 or "," not in normalized:
        raise CardValidationError(
            "Адрес выглядит слишком общим. Укажите регион, населённый пункт, улицу или дом."
        )

    return normalized


@dataclass(frozen=True)
class BusinessPoint:
    name: str
    short_name: str
    city: str
    address: str
    phone: str
    whatsapp: str
    category: str
    extra_categories: list[str]
    work_hours: str
    seasonal: bool
    note: str
    description: str

    @classmethod
    def from_csv_row(cls, row: dict[str, object]) -> "BusinessPoint":
        validate_required(row)

        phone = normalize_phone(row.get("phone"))
        address = validate_address(normalize_text(row.get("address")))
        name = normalize_text(row.get("name"))

        return cls(
            name=name,
            short_name=normalize_text(row.get("short_name")) or name,
            city=normalize_text(row.get("city")),
            address=address,
            phone=phone,
            whatsapp=normalize_whatsapp(row.get("whatsapp"), phone),
            category=normalize_text(row.get("category")),
            extra_categories=split_extra_categories(row.get("extra_categories")),
            work_hours=normalize_text(row.get("work_hours")),
            seasonal=parse_bool(row.get("seasonal")),
            note=normalize_text(row.get("note")),
            description=normalize_text(row.get("description")),
        )

    def to_yandex_card(self) -> dict:
        moderation_note = SEASONAL_NOTE if self.seasonal else self.note
        return {
            "name": self.name,
            "short_name": self.short_name,
            "city": self.city,
            "address": self.address,
            "phone": self.phone,
            "whatsapp": self.whatsapp,
            "category": self.category,
            "extra_categories": self.extra_categories,
            "work_hours": self.work_hours,
            "seasonal": self.seasonal,
            "description": self.description,
            "moderation_note": moderation_note,
        }
