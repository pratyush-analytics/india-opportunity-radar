"""
India Opportunity Radar — Telegram Bot

A personal Telegram bot that tracks government exams, jobs, internships,
scholarships, fellowships, and programmes from Google Sheets.

Usage:
    python main.py
"""

import os
import functools

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from opportunity_feed import (
    format_opportunities,
    format_from_sheets,
    format_deadlines,
    format_matches,
)
from sheets_client import get_opportunities, get_deadlines, get_matches

# Load .env so TELEGRAM_BOT_TOKEN (and others) are available
load_dotenv()

# Re-read token after load_dotenv (config.py also calls load_dotenv,
# but we keep this for the explicit check below).
TOKEN = TELEGRAM_BOT_TOKEN or os.getenv("TELEGRAM_BOT_TOKEN")


# ---------------------------------------------------------------------------
# Owner-only access decorator
# ---------------------------------------------------------------------------

def owner_only(handler):
    """
    Decorator that restricts a command handler to the bot owner.

    If TELEGRAM_CHAT_ID is set in .env, only messages from that user ID
    are processed. If it is not set, all users are allowed (backward
    compatible).
    """
    @functools.wraps(handler)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = TELEGRAM_CHAT_ID or os.getenv("TELEGRAM_CHAT_ID")
        if chat_id:
            if update.effective_user.id != int(chat_id):
                await update.message.reply_text(
                    "This bot is for personal use only."
                )
                return
        return await handler(update, context)
    return wrapper


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------

@owner_only
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a welcome message listing all available commands."""
    try:
        await update.message.reply_text(
            "🇮🇳 *Welcome to India Opportunity Radar!*\n\n"
            "Track government exams, jobs, internships, scholarships, "
            "fellowships, and programmes — all from one bot.\n\n"
            "*Commands:*\n"
            "/latest — All active opportunities\n"
            "/exams — Government exams\n"
            "/jobs — Job openings\n"
            "/internships — Internship opportunities\n"
            "/scholarships — Scholarships\n"
            "/fellowships — Fellowships\n"
            "/matches — Opportunities matching your profile\n"
            "/deadlines — Upcoming deadlines (next 14 days)\n"
            "/help — Show this help message\n\n"
            "Data is sourced from official government and institutional websites.",
            parse_mode="Markdown",
        )
    except Exception as e:
        print(f"[main] Error in /start: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all available commands."""
    try:
        await update.message.reply_text(
            "*India Opportunity Radar — Help*\n\n"
            "/start — Welcome & overview\n"
            "/latest — All active opportunities\n"
            "/exams — Government exams\n"
            "/jobs — Job openings\n"
            "/internships — Internship opportunities\n"
            "/scholarships — Scholarships\n"
            "/fellowships — Fellowships\n"
            "/matches — Opportunities matching your profile\n"
            "/deadlines — Upcoming deadlines (next 14 days)\n"
            "/help — Show this help message",
            parse_mode="Markdown",
        )
    except Exception as e:
        print(f"[main] Error in /help: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def latest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all active opportunities from Google Sheets (falls back to hardcoded)."""
    try:
        records = get_opportunities()
        if records is not None:
            msg = format_from_sheets(records, title="🇮🇳 Latest Opportunities")
        else:
            # Sheets unavailable — fall back to the hardcoded feed
            msg = format_opportunities()
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        print(f"[main] Error in /latest: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def exams(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show active exam opportunities."""
    try:
        records = get_opportunities(category="exam")
        msg = format_from_sheets(records, title="📝 Government Exams")
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        print(f"[main] Error in /exams: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def jobs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show active job opportunities."""
    try:
        records = get_opportunities(category="job")
        msg = format_from_sheets(records, title="💼 Job Openings")
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        print(f"[main] Error in /jobs: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def internships(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show active internship opportunities."""
    try:
        records = get_opportunities(category="internship")
        msg = format_from_sheets(records, title="🎓 Internship Opportunities")
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        print(f"[main] Error in /internships: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def scholarships(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show active scholarship opportunities."""
    try:
        records = get_opportunities(category="scholarship")
        msg = format_from_sheets(records, title="🏅 Scholarships")
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        print(f"[main] Error in /scholarships: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def fellowships(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show active fellowship opportunities."""
    try:
        records = get_opportunities(category="fellowship")
        msg = format_from_sheets(records, title="🤝 Fellowships")
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        print(f"[main] Error in /fellowships: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def matches_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show opportunities matching the user's profile."""
    try:
        records = get_matches()
        msg = format_matches(records)
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        print(f"[main] Error in /matches: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


@owner_only
async def deadlines_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show opportunities with deadlines in the next 14 days."""
    try:
        records = get_deadlines(within_days=14)
        msg = format_deadlines(records)
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        print(f"[main] Error in /deadlines: {e}")
        await update.message.reply_text(
            "Something went wrong. Please try again later."
        )


# ---------------------------------------------------------------------------
# Bot entry point
# ---------------------------------------------------------------------------

def main():
    """Build the Telegram bot application and start polling."""
    if not TOKEN:
        print("Token missing. Check your .env file.")
        return

    app = Application.builder().token(TOKEN).build()

    # Register command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("latest", latest))
    app.add_handler(CommandHandler("exams", exams))
    app.add_handler(CommandHandler("jobs", jobs))
    app.add_handler(CommandHandler("internships", internships))
    app.add_handler(CommandHandler("scholarships", scholarships))
    app.add_handler(CommandHandler("fellowships", fellowships))
    app.add_handler(CommandHandler("matches", matches_cmd))
    app.add_handler(CommandHandler("deadlines", deadlines_cmd))

    print("India Opportunity Radar is running!")
    app.run_polling()


if __name__ == "__main__":
    main()
