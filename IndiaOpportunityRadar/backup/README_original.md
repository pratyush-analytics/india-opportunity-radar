# India Opportunity Radar

A beginner-friendly Telegram bot that shares a small, manually curated list of official recruitment updates.

## Run the bot

1. Open PowerShell and move into this project folder:
   `cd C:\Users\praty\IndiaOpportunityRadar`
2. Activate the existing virtual environment:
   `.\.venv\Scripts\Activate.ps1`
3. Check that `.env` contains `TELEGRAM_BOT_TOKEN=...`. Keep the token private; do not paste it into chats or screenshots.
4. Start the bot:
   `python main.py`
5. Open the bot in Telegram and send `/start`, `/latest`, and `/exams`.

`/latest` and `/exams` show a manually reviewed starter list. It is not an automatic/live scraper. Check every official source for current eligibility, deadlines, and application status before applying.

## Update the feed

Edit `opportunity_feed.py` and add an item to `OPPORTUNITIES`. Each item has a title, agency, category, short update, official source name and URL, and the date it was checked. Keep the source URL on the agency's official domain and update `verified_on` only after checking that source. `category` can be `exam` or another category you add later.
