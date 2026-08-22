import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
AI_API_KEY = os.getenv("AI_API_KEY", "YOUR_AI_API_KEY_HERE")
AI_PROVIDER = os.getenv("AI_PROVIDER", "openai")  # openai, gemini, claude

ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "bot_database.db")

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
