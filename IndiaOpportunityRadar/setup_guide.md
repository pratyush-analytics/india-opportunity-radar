# India Opportunity Radar — Setup Guide

Step-by-step instructions to get the system running. Complete each section in order.

---

## 1. Prerequisites

- **Python 3.10+** installed (you have 3.14.3)
- **Telegram** account
- **Google** account
- **n8n Cloud** account — sign up free at [app.n8n.cloud](https://app.n8n.cloud)
- (Optional) **Google Gemini API key** — free tier at [aistudio.google.com](https://aistudio.google.com)

---

## 2. Telegram Bot Setup

> **If you previously exposed a bot token, complete step 2a first.**

### 2a. Rotate a compromised token (if needed)

1. Open Telegram and message **@BotFather**.
2. Send `/revoke`.
3. Select your bot.
4. BotFather will invalidate the old token and give you a new one.
5. Update `.env` with the new token.

### 2b. Create a new bot (if you don't have one)

1. Message **@BotFather** on Telegram.
2. Send `/newbot`.
3. Follow the prompts to name your bot.
4. Copy the token BotFather gives you. **Never share this token.**

### 2c. Get your Telegram Chat ID

1. Message **@userinfobot** on Telegram.
2. It replies with your numeric user ID (e.g., `123456789`).
3. This is your `TELEGRAM_CHAT_ID`.

---

## 3. Google Sheets Setup

1. Go to [sheets.google.com](https://sheets.google.com) and create a new spreadsheet.
2. Name it **India Opportunity Radar**.
3. Follow the instructions in `sheets_template.md` to create all 5 tabs with headers.
4. Copy the **Spreadsheet ID** from the URL:
   ```
   https://docs.google.com/spreadsheets/d/THIS_IS_YOUR_SPREADSHEET_ID/edit
   ```

---

## 4. Google Cloud Service Account

1. Go to [console.cloud.google.com](https://console.cloud.google.com).
2. Create a new project (or use an existing one).
3. Enable these APIs:
   - **Google Sheets API** — search "Sheets" in the API Library
   - **Google Drive API** — search "Drive" in the API Library
4. Go to **IAM & Admin → Service Accounts**.
5. Click **Create Service Account**.
6. Give it a name like `india-radar-bot`.
7. Skip the optional permissions steps.
8. Click on the created service account → **Keys** tab → **Add Key** → **Create new key** → **JSON**.
9. Download the JSON file.
10. Rename it to `credentials.json` and place it in the project root:
    ```
    C:\Users\praty\IndiaOpportunityRadar\credentials.json
    ```
11. Open the JSON file and find the `client_email` field (looks like `india-radar-bot@project.iam.gserviceaccount.com`).
12. Go back to your Google Sheet → **Share** → paste the service account email → set to **Editor** → **Send**.

> **Security:** `credentials.json` is already in `.gitignore`. Never commit it.

---

## 5. Environment Variables

Edit the `.env` file in the project root:

```
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
TELEGRAM_CHAT_ID=your_numeric_chat_id
GOOGLE_SHEETS_ID=your_spreadsheet_id_from_url
GOOGLE_CREDENTIALS_FILE=credentials.json
GEMINI_API_KEY=your_gemini_api_key_optional
```

Replace each value with your actual credentials. Do not add quotes around values.

---

## 6. Python Bot Setup

Open PowerShell and run:

```powershell
cd C:\Users\praty\IndiaOpportunityRadar
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Test the Telegram connection:

```powershell
python test_telegram.py
```

Expected output:
```
Telegram connection successful!
Bot username: @YourBotName
```

### Start the bot:

```powershell
python main.py
```

Then open your bot in Telegram and send `/start`.

---

## 7. n8n Cloud Setup

### 7a. Configure credentials in n8n

1. Log in to your n8n Cloud instance.
2. Go to **Credentials** (left sidebar).
3. Add **Google Sheets OAuth2 API** or **Google Sheets Service Account**:
   - Upload or paste your service account JSON.
   - Name it: `Google Sheets - IndiaRadar`
4. Add **Telegram API**:
   - Paste your bot token.
   - Name it: `Telegram Bot - IndiaRadar`
5. (Optional) Set environment variables in n8n:
   - Go to **Settings → Variables**.
   - Add `GOOGLE_SHEETS_ID` = your spreadsheet ID.
   - Add `TELEGRAM_CHAT_ID` = your numeric chat ID.
   - Add `GEMINI_API_KEY` = your Gemini key (for WF-02).

### 7b. Import workflows

1. Go to **Workflows** in n8n.
2. Click the **⋮** menu → **Import from file**.
3. Import each file from `n8n_workflows/` **in this order**:
   - `WF01_opportunity_discovery.json`
   - `WF02_ai_classification.json`
   - `WF03_instant_notifications.json`
   - `WF04_deadline_digest.json`
   - `WF05_telegram_commands.json`
4. After importing each workflow:
   - Open it.
   - Click each Google Sheets node and select your `Google Sheets - IndiaRadar` credential.
   - Click each Telegram node and select your `Telegram Bot - IndiaRadar` credential.
   - If the spreadsheet ID is set via environment variable, it will auto-fill. Otherwise, manually enter it.
   - **Save** the workflow.

### 7c. Test each workflow manually

1. Open WF-01 and click **Test Workflow**. Check your Google Sheet — new rows should appear in the Opportunities and Monitoring_Logs tabs.
2. Open WF-02 and click **Test Workflow**. Check that Status changed from "new" to "active" and AI fields are filled.
3. Open WF-03 and click **Test Workflow**. Check Telegram for notification messages.
4. Open WF-04 and click **Test Workflow**. Check Telegram for the daily digest.
5. Open WF-05 — this uses a webhook. Copy the test webhook URL and POST to it:
   ```
   curl -X POST YOUR_WEBHOOK_URL -H "Content-Type: application/json" -d '{"command":"status"}'
   ```

### 7d. Activate workflows

Once all tests pass, **activate** (toggle on) each workflow:
- WF-01: Runs every 6 hours
- WF-02: Runs every 2 hours
- WF-03: Runs every 30 minutes
- WF-04: Runs daily at 8:00 AM (Asia/Kolkata)
- WF-05: Always listening (webhook)

---

## 8. Security Checklist

- [ ] `.env` file is NOT committed to Git (check with `git status`).
- [ ] `credentials.json` is NOT committed to Git.
- [ ] Telegram bot token was rotated if previously exposed.
- [ ] Google Sheet is shared only with the service account.
- [ ] n8n credentials are stored in n8n's encrypted credential store.
- [ ] No secrets appear in workflow JSON files or Python source code.

---

## 9. Troubleshooting

| Problem | Solution |
|---------|----------|
| `Token missing. Check your .env file.` | Verify `.env` has `TELEGRAM_BOT_TOKEN=...` with no quotes. |
| `Error authenticating with Google` | Check `credentials.json` exists and the service account has Editor access to the Sheet. |
| `No opportunities found` | The Sheet is empty. Run WF-01 first to populate it, or manually add a test row. |
| Bot says "This bot is for personal use only." | Your `TELEGRAM_CHAT_ID` in `.env` doesn't match your Telegram user ID. Check with @userinfobot. |
| n8n workflow errors on Google Sheets node | Verify the credential is selected, spreadsheet ID is correct, and tab names match exactly (Opportunities, Sources, etc.). |
| WF-02 AI classification returns defaults | Check that `GEMINI_API_KEY` is set in n8n environment variables. The free tier has rate limits. |
| Daily digest not arriving | WF-04 uses `0 8 * * *` cron (8 AM). Verify the workflow timezone is set to `Asia/Kolkata`. |

---

## 10. Daily Operation

Once everything is running:

- **Morning:** You receive a daily digest at 8 AM with new opportunities and deadline reminders.
- **Throughout the day:** Instant alerts for high/medium priority opportunities.
- **On demand:** Use bot commands (`/latest`, `/exams`, `/deadlines`, `/matches`, etc.) to browse opportunities.
- **Deadlines:** Automatic reminders at 14, 7, 3, 1, and 0 days before each deadline.
- **Manual refresh:** POST to the WF-05 webhook with `{"command":"refresh"}` to trigger an immediate source check.
