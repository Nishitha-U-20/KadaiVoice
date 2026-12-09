"""Environment-based settings. No secrets live here; everything has a safe default."""
import os
from datetime import datetime, timedelta, timezone

DB_PATH = os.getenv("KADAI_DB_PATH", "data/kadaivoice.db")
SHOP_NAME = os.getenv("KADAI_SHOP_NAME", "Sri Murugan Stores")
SHOP_NAME_TA = os.getenv("KADAI_SHOP_NAME_TA", "ஸ்ரீ முருகன் ஸ்டோர்ஸ்")
SEED_DEMO = os.getenv("KADAI_SEED_DEMO", "1") == "1"
RESET_DEMO = os.getenv("KADAI_RESET_DEMO", "0") == "1"
TZ_NAME = os.getenv("TZ", "Asia/Kolkata")
DEFAULT_LANG = os.getenv("KADAI_DEFAULT_LANG", "both")  # en | ta | both

_IST = timezone(timedelta(hours=5, minutes=30))


def _tz():
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(TZ_NAME)
    except Exception:  # tzdata missing -> fall back to IST
        return _IST


def now() -> datetime:
    """Naive local (shop) time, second precision. Tests may monkeypatch this."""
    return datetime.now(_tz()).replace(tzinfo=None, microsecond=0)


def today():
    return now().date()
