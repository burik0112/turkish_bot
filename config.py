import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
AI_API_KEY = os.getenv("AI_API_KEY", "YOUR_AI_API_KEY_HERE")
AI_PROVIDER = os.getenv("AI_PROVIDER", "openai")

ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]

DATABASE_URL = os.getenv("DATABASE_URL", "")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL topilmadi! PostgreSQL URL o'rnatilishi shart.")

LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]
CATEGORIES = [
    "Kundalik gapirish",
    "Turmush tarzi",
    "Ta'lim",
    "Ish",
    "Sayohat",
    "Oshxona",
    "Sog'liq",
    "Texnologiya",
    "Madaniyat",
    "Sport"
]
