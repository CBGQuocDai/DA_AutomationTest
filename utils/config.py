"""Đọc cấu hình chạy test từ biến môi trường (file .env)."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


@dataclass(frozen=True)
class Config:
    base_url: str
    browser: str
    headless: bool
    timeout: int

    admin_email: str
    admin_password: str
    customer_email: str
    customer_password: str

    owned_book: str
    unowned_book: str
    search_keyword: str
    search_category: str
    admin_book: str
    assigned_author: str
    assigned_category: str
    assigned_voice: str

    @classmethod
    def load(cls) -> "Config":
        return cls(
            base_url=_env("BASE_URL", "http://localhost:3000").rstrip("/"),
            browser=_env("BROWSER", "chrome").lower(),
            headless=_env("HEADLESS", "false").lower() in ("1", "true", "yes"),
            timeout=int(_env("TIMEOUT", "15")),
            admin_email=_env("ADMIN_EMAIL", "anv@test.com"),
            admin_password=_env("ADMIN_PASSWORD", "Da123456"),
            customer_email=_env("CUSTOMER_EMAIL", "vietphap123@gmail.com"),
            customer_password=_env("CUSTOMER_PASSWORD", "Abcd1234"),
            owned_book=_env("OWNED_BOOK_TITLE", "Đắc nhân tâm"),
            unowned_book=_env("UNOWNED_BOOK_TITLE", "Đi tìm lẽ sống"),
            search_keyword=_env("SEARCH_KEYWORD", "đắc nhân"),
            search_category=_env("SEARCH_CATEGORY", "Tâm lý học"),
            admin_book=_env("ADMIN_BOOK_TITLE", "Đắc nhân tâm"),
            assigned_author=_env("ASSIGNED_AUTHOR", "Dale Carnegie"),
            assigned_category=_env("ASSIGNED_CATEGORY", "Tâm lý học"),
            assigned_voice=_env("ASSIGNED_VOICE", "Giọng nam 1"),
        )
