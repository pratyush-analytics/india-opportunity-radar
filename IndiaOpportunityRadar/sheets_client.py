"""
Google Sheets interface for India Opportunity Radar.

Uses gspread + google-auth to read the "Opportunities" tab from a
Google Spreadsheet. All functions return None on error so the bot
never crashes — errors are logged to the console instead.
"""

from datetime import datetime, date

import gspread
from google.oauth2.service_account import Credentials

from config import GOOGLE_SHEETS_ID, GOOGLE_CREDENTIALS_FILE

# Scopes required for reading/writing the spreadsheet
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.readonly",
]


# ---------------------------------------------------------------------------
# Authentication helpers
# ---------------------------------------------------------------------------

def get_sheets_client():
    """Return an authenticated gspread client using service account credentials."""
    try:
        creds = Credentials.from_service_account_file(
            GOOGLE_CREDENTIALS_FILE, scopes=SCOPES
        )
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        print(f"[sheets_client] Error authenticating with Google: {e}")
        return None


def get_spreadsheet():
    """Open and return the spreadsheet identified by GOOGLE_SHEETS_ID."""
    try:
        client = get_sheets_client()
        if client is None:
            return None
        spreadsheet = client.open_by_key(GOOGLE_SHEETS_ID)
        return spreadsheet
    except Exception as e:
        print(f"[sheets_client] Error opening spreadsheet: {e}")
        return None


# ---------------------------------------------------------------------------
# Data-reading helpers
# ---------------------------------------------------------------------------

def _get_all_records():
    """Internal helper — fetch all rows from the 'Opportunities' tab as dicts."""
    spreadsheet = get_spreadsheet()
    if spreadsheet is None:
        return None
    worksheet = spreadsheet.worksheet("Opportunities")
    records = worksheet.get_all_records()
    return records


def get_opportunities(category=None, status="active"):
    """
    Read the Opportunities tab and return a filtered list of dicts.

    Args:
        category: Filter by Category column (e.g. "exam", "job"). None = all.
        status:   Filter by Status column. Default "active".

    Returns:
        List of dicts on success, None on error.
    """
    try:
        records = _get_all_records()
        if records is None:
            return None

        filtered = []
        for row in records:
            # Match status (case-insensitive)
            row_status = str(row.get("Status", "")).strip().lower()
            if status and row_status != status.lower():
                continue

            # Match category if specified (case-insensitive)
            if category:
                row_category = str(row.get("Category", "")).strip().lower()
                if row_category != category.lower():
                    continue

            filtered.append(row)

        return filtered

    except Exception as e:
        print(f"[sheets_client] Error fetching opportunities: {e}")
        return None


def get_deadlines(within_days=14):
    """
    Return opportunities whose Application_Deadline falls within `within_days`
    from today, sorted by days remaining (ascending).

    Each returned dict gets an extra `_days_left` key (int).

    Returns:
        Sorted list of dicts on success, None on error.
    """
    try:
        records = _get_all_records()
        if records is None:
            return None

        today = date.today()
        upcoming = []

        for row in records:
            deadline_str = str(row.get("Application_Deadline", "")).strip()
            if not deadline_str:
                continue

            try:
                # Try YYYY-MM-DD format first, then YYYY-MM-DD HH:MM:SS
                if " " in deadline_str:
                    deadline_date = datetime.strptime(
                        deadline_str, "%Y-%m-%d %H:%M:%S"
                    ).date()
                else:
                    deadline_date = datetime.strptime(
                        deadline_str, "%Y-%m-%d"
                    ).date()
            except ValueError:
                continue  # Skip rows with unparseable dates

            days_left = (deadline_date - today).days

            # Only include deadlines that are upcoming (0 to within_days)
            if 0 <= days_left <= within_days:
                row["_days_left"] = days_left
                upcoming.append(row)

        # Sort by days remaining, soonest first
        upcoming.sort(key=lambda r: r["_days_left"])
        return upcoming

    except Exception as e:
        print(f"[sheets_client] Error fetching deadlines: {e}")
        return None


def get_matches():
    """
    Return active opportunities where Eligibility_Status is 'eligible' or
    'possibly_eligible', sorted by Relevance_Score descending.

    Returns:
        Sorted list of dicts on success, None on error.
    """
    try:
        records = _get_all_records()
        if records is None:
            return None

        matched = []
        for row in records:
            status = str(row.get("Status", "")).strip().lower()
            eligibility = str(row.get("Eligibility_Status", "")).strip().lower()

            if status == "active" and eligibility in ("eligible", "possibly_eligible"):
                matched.append(row)

        # Sort by Relevance_Score descending (treat non-numeric as 0)
        def score_key(r):
            try:
                return float(r.get("Relevance_Score", 0))
            except (ValueError, TypeError):
                return 0.0

        matched.sort(key=score_key, reverse=True)
        return matched

    except Exception as e:
        print(f"[sheets_client] Error fetching matches: {e}")
        return None
