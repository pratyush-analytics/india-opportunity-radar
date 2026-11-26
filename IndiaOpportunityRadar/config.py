"""
Central configuration for India Opportunity Radar.

All secrets are loaded from environment variables (via .env file).
Never hardcode tokens, API keys, or credentials here.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Telegram Configuration ---
# Bot token from @BotFather
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Owner's personal chat ID — used to restrict bot access to you only.
# Leave unset in .env to allow all users (backward compatible).
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# --- Google Sheets Configuration ---
# The spreadsheet ID from your Google Sheets URL
GOOGLE_SHEETS_ID = os.getenv("GOOGLE_SHEETS_ID")

# Path to the service account credentials JSON file
GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")

# --- Opportunity Categories ---
CATEGORIES = [
    "exam",
    "job",
    "internship",
    "scholarship",
    "fellowship",
    "programme",
]

# --- User Profile (used for matching / relevance) ---
USER_PROFILE = {
    "education": "B.Com (Hons.)",
    "year": "2nd year",
    "country": "India",
    "interests": [
        "Finance",
        "Accounting",
        "Data Analytics",
        "AI",
        "FinTech",
    ],
}
