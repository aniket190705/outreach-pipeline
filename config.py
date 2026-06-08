"""
config.py — Load and validate all environment variables.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    val = os.getenv(key)
    if not val or val.startswith("your_"):
        raise EnvironmentError(
            f"\n[CONFIG ERROR] '{key}' is not set in your .env file.\n"
            f"  Copy .env.example → .env and fill in your API keys.\n"
        )
    return val


def _optional(key: str, default: str) -> str:
    return os.getenv(key, default)


# ── API Keys ──────────────────────────────────────────────────────────────
OCEAN_API_KEY       = _require("OCEAN_API_KEY")
PROSPEO_API_KEY     = _require("PROSPEO_API_KEY")
BREVO_API_KEY       = _require("BREVO_API_KEY")
GEMINI_API_KEY      = _require("GEMINI_API_KEY")

# ── Sender Identity ───────────────────────────────────────────────────────
SENDER_NAME         = _require("SENDER_NAME")
SENDER_EMAIL        = _require("SENDER_EMAIL")

# ── Tuning ────────────────────────────────────────────────────────────────
MAX_LOOKALIKES              = int(_optional("MAX_LOOKALIKES", "10"))
MAX_CONTACTS_PER_COMPANY    = int(_optional("MAX_CONTACTS_PER_COMPANY", "3"))
RATE_LIMIT_DELAY            = float(_optional("RATE_LIMIT_DELAY", "1.5"))
MAX_RETRIES                 = int(_optional("MAX_RETRIES", "3"))
