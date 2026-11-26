import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from opportunity_feed import format_opportunities

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🇮🇳 Welcome to India Opportunity Radar!\n\n"
        "Track government exams, vacancies, internships, "
        "and student opportunities.\n\n"
        "/latest - Latest opportunities\n"
        "/exams - Government exams\n"
        "/internships - Internship opportunities\n"
        "/help - Help and commands\n\n"
        "Live opportunity tracking is coming soon."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "India Opportunity Radar\n\n"
        "/start - Open the bot\n"
        "/latest - Latest opportunities\n"
        "/exams - Government exams\n"
        "/internships - Internship opportunities"
    )


async def latest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(format_opportunities())


async def exams(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(format_opportunities(category="exam"))


async def internships(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Internship listings are not included in this first feed yet.\n"
        "Please check official ministry, department, or institution websites."
    )


def main():
    if not TOKEN:
        print("Token missing. Check your .env file.")
        return

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("latest", latest))
    app.add_handler(CommandHandler("exams", exams))
    app.add_handler(CommandHandler("internships", internships))

    print("India Opportunity Radar is running!")
    app.run_polling()


if __name__ == "__main__":
    main()
