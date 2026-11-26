# India Opportunity Radar

A personal opportunity tracking and notification system that automatically discovers government exams, jobs, internships, scholarships, fellowships, and programmes from official Indian sources.

## Architecture

```
Official Government Websites
        │
        ▼
   n8n Cloud (WF-01)         ──► scrapes sources every 6 hours
        │
        ▼
   AI Processing (WF-02)     ──► classifies, scores, matches (Gemini, optional)
        │
        ▼
   Google Sheets              ──► central database (5 tabs)
        │
        ├──► n8n (WF-03)      ──► instant Telegram alerts
        ├──► n8n (WF-04)      ──► daily digest + deadline reminders
        └──► Python Bot       ──► interactive commands (/latest, /exams, etc.)
```

## Features

- **10 official sources** monitored automatically (UPSC, SSC, IBPS, NTA, NSP, NCS, UGC, MyGov, AICTE, ICAI)
- **Duplicate detection** via SHA-256 hashing
- **AI classification** with eligibility matching for B.Com (Hons.) / Finance profile
- **Instant alerts** for high-priority opportunities
- **Daily digest** at 8 AM IST with deadline reminders (14, 7, 3, 1, 0 days)
- **10 bot commands** reading live data from Google Sheets
- **Fallback mode** — bot works with hardcoded data if Sheets is unavailable
- **Owner-only access** — bot restricted to your Telegram user ID

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message and command list |
| `/help` | Show all available commands |
| `/latest` | All active opportunities |
| `/exams` | Government exams |
| `/jobs` | Job openings |
| `/internships` | Internship opportunities |
| `/scholarships` | Scholarships |
| `/fellowships` | Fellowships |
| `/matches` | Opportunities matching your profile |
| `/deadlines` | Upcoming deadlines (next 14 days) |

## Quick Start

1. Set up credentials — see `setup_guide.md`
2. Create the Google Sheet — see `sheets_template.md`
3. Configure `.env` with your tokens and IDs
4. Run `pip install -r requirements.txt` and `python main.py`
5. Import n8n workflows from `n8n_workflows/` and activate

## Project Structure

```
IndiaOpportunityRadar/
├── main.py                  # Telegram bot (10 commands, owner-only)
├── config.py                # Central configuration
├── sheets_client.py         # Google Sheets read interface
├── opportunity_feed.py      # Message formatting + hardcoded fallback
├── test_telegram.py         # Bot token connection test
├── requirements.txt         # Python dependencies
├── sources.json             # Official source registry (10 sources)
├── .env                     # Secrets (git-ignored)
├── .gitignore               # Excludes secrets and venv
├── README.md                # This file
├── setup_guide.md           # Full setup instructions
├── sheets_template.md       # Google Sheets tab/header specification
├── n8n_workflows/
│   ├── WF01_opportunity_discovery.json
│   ├── WF02_ai_classification.json
│   ├── WF03_instant_notifications.json
│   ├── WF04_deadline_digest.json
│   └── WF05_telegram_commands.json
├── tests/
│   └── validate_all.py      # Automated validation suite
└── backup/
    ├── main_original.py
    ├── opportunity_feed_original.py
    └── README_original.md
```

## Sources

All sources are official government or institutional websites. See `sources.json` for details.
CSS selectors are marked `needs_verification` — verify against live page structure before first run.

## Security

- All secrets stored in `.env` (git-ignored)
- Google credentials in `credentials.json` (git-ignored)
- n8n credentials stored in n8n's encrypted credential store
- No secrets in source code or workflow JSON files
- Bot restricted to owner's Telegram user ID

## Disclaimer

This is a personal-use project. It is not affiliated with any government body. Always verify eligibility, deadlines, and application status on the official source before applying.
