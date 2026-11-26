"""
Opportunity formatting for India Opportunity Radar.

Contains:
- OPPORTUNITIES: hardcoded starter feed (fallback when Sheets is unavailable)
- format_opportunities(): formats the hardcoded feed for Telegram
- format_from_sheets(): formats live Google Sheets records for Telegram
- format_deadlines(): formats upcoming deadlines with urgency indicators
- format_matches(): formats matched/eligible opportunities
"""

from datetime import date, datetime

REVIEWED_ON = date(2026, 10, 28)

# ---------------------------------------------------------------------------
# Hardcoded fallback feed (original starter data)
# ---------------------------------------------------------------------------

OPPORTUNITIES = [
    {
        "title": "Engineering Services (Preliminary) Examination, 2027",
        "agency": "UPSC",
        "category": "exam",
        "update": "Exam notification is listed on UPSC What's New and Active Examinations.",
        "source_name": "UPSC What's New",
        "source_url": "https://www.upsc.gov.in/whats-new",
        "verified_on": REVIEWED_ON,
    },
    {
        "title": "Junior Engineer Examination, 2026",
        "agency": "SSC",
        "category": "exam",
        "update": "SSC published a revised-dates notice; check the notice board for the current schedule.",
        "source_name": "SSC Notice Board",
        "source_url": "https://ssc.gov.in/",
        "verified_on": REVIEWED_ON,
    },
    {
        "title": "CRP-PO/MTs-XVI",
        "agency": "IBPS",
        "category": "exam",
        "update": "Official CRP notification is listed; check IBPS for current application and exam status.",
        "source_name": "IBPS CRP Updates",
        "source_url": "https://www.ibps.in/index.php/crp-updates/",
        "verified_on": REVIEWED_ON,
    },
]


def format_opportunities(category=None):
    """Return a Telegram-friendly list from the hardcoded feed (fallback)."""
    items = [
        item for item in OPPORTUNITIES
        if category is None or item["category"] == category
    ]
    if not items:
        return "No listings are available yet. Please check back later."

    lines = ["🇮🇳 Official opportunity updates", ""]
    for item in items:
        lines.extend(
            [
                f"• {item['title']} — {item['agency']}",
                item["update"],
                f"Source: {item['source_name']} ({item['source_url']})",
                f"Checked: {item['verified_on'].strftime('%d %b %Y')}",
                "",
            ]
        )
    lines.append(
        "Confirm eligibility, deadlines, and application status "
        "on the official source before applying."
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Telegram message-size limit
# ---------------------------------------------------------------------------
TELEGRAM_MAX_LENGTH = 4096


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _truncate(text, max_len=150):
    """Truncate text to max_len characters, adding '…' if trimmed."""
    if not text:
        return ""
    text = str(text).strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "…"


def _days_left_for(row):
    """Calculate days remaining until Application_Deadline. Returns int or None."""
    deadline_str = str(row.get("Application_Deadline", "")).strip()
    if not deadline_str:
        return None
    try:
        if " " in deadline_str:
            dl = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M:%S").date()
        else:
            dl = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        return (dl - date.today()).days
    except ValueError:
        return None


def _category_badge(category):
    """Return an emoji badge for a category string."""
    badges = {
        "exam": "📝",
        "job": "💼",
        "internship": "🎓",
        "scholarship": "🏅",
        "fellowship": "🤝",
        "programme": "📋",
    }
    cat = str(category).strip().lower()
    return badges.get(cat, "📌")


# ---------------------------------------------------------------------------
# Formatters for Google Sheets data
# ---------------------------------------------------------------------------

def format_from_sheets(records, title="🇮🇳 Official opportunity updates"):
    """
    Format a list of opportunity dicts (from sheets_client) into a
    Telegram-friendly message string.

    Returns a ready-to-send string. Respects the 4096-char Telegram limit.
    """
    if not records:
        return "No opportunities found. Please try again later."

    lines = [f"*{title}*", ""]
    total = len(records)

    for idx, row in enumerate(records):
        entry_lines = []

        # Title — Organization
        org = row.get("Organization", "")
        entry_lines.append(f"• *{row.get('Title', 'Untitled')}*" +
                           (f" — {org}" if org else ""))

        # Category badge
        category = row.get("Category", "")
        if category:
            entry_lines.append(f"  {_category_badge(category)} {category.capitalize()}")

        # Deadline with days remaining
        deadline_str = str(row.get("Application_Deadline", "")).strip()
        if deadline_str:
            days = _days_left_for(row)
            if days is not None and days >= 0:
                entry_lines.append(f"  📅 Deadline: {deadline_str} ({days} day{'s' if days != 1 else ''} left)")
            else:
                entry_lines.append(f"  📅 Deadline: {deadline_str}")

        # Summary or Description (truncated)
        summary = row.get("Summary", "") or row.get("Description", "")
        if summary:
            entry_lines.append(f"  {_truncate(summary)}")

        # Source / Application URL
        url = row.get("Application_URL", "") or row.get("Notification_URL", "")
        if url:
            entry_lines.append(f"  🔗 {url}")

        entry_lines.append("")  # blank separator

        # Check if adding this entry would exceed the Telegram limit
        candidate = "\n".join(lines + entry_lines)
        remaining = total - idx
        overflow_note = f"\n… and {remaining} more. Use /latest for the full list."

        if len(candidate) + len(overflow_note) > TELEGRAM_MAX_LENGTH and idx > 0:
            lines.append(f"… and {remaining} more. Use /latest for the full list.")
            break

        lines.extend(entry_lines)
    else:
        # All records fit — add the footer disclaimer
        lines.append(
            "⚠️ Confirm eligibility, deadlines, and application status "
            "on the official source before applying."
        )

    return "\n".join(lines)


def format_deadlines(records):
    """
    Format deadline records with urgency emoji.

    Urgency levels:
      🔴 0-1 days   🟠 2-3 days   🟡 4-7 days   🟢 8-14 days
    """
    if not records:
        return "No upcoming deadlines found. Check back later!"

    lines = ["*⏰ Upcoming Deadlines*", ""]

    for row in records:
        days = row.get("_days_left")
        if days is None:
            days = _days_left_for(row)
        if days is None:
            continue

        # Pick urgency emoji
        if days <= 1:
            emoji = "🔴"
        elif days <= 3:
            emoji = "🟠"
        elif days <= 7:
            emoji = "🟡"
        else:
            emoji = "🟢"

        title = row.get("Title", "Untitled")
        org = row.get("Organization", "")
        deadline = str(row.get("Application_Deadline", "")).strip()
        apply_url = row.get("Application_URL", "")

        line = f"{emoji} *{days} day{'s' if days != 1 else ''}* — {title}"
        if org:
            line += f" ({org})"
        lines.append(line)
        lines.append(f"  📅 {deadline}")
        if apply_url:
            lines.append(f"  🔗 Apply: {apply_url}")
        lines.append("")

    if len(lines) <= 2:
        return "No upcoming deadlines found. Check back later!"

    lines.append("⚠️ Verify deadlines on the official website before applying.")
    return "\n".join(lines)


def format_matches(records):
    """
    Format matched/eligible opportunities showing relevance score,
    eligibility status, title, organization, and eligibility reason.
    """
    if not records:
        return "No matching opportunities found for your profile right now."

    lines = ["*🎯 Opportunities Matching Your Profile*", ""]

    for row in records:
        title = row.get("Title", "Untitled")
        org = row.get("Organization", "")
        score = row.get("Relevance_Score", "N/A")
        eligibility = str(row.get("Eligibility_Status", "")).replace("_", " ").title()
        reason = row.get("Eligibility_Reason", "")

        # Score badge
        try:
            score_val = float(score)
            if score_val >= 0.8:
                score_emoji = "🟢"
            elif score_val >= 0.5:
                score_emoji = "🟡"
            else:
                score_emoji = "🟠"
        except (ValueError, TypeError):
            score_emoji = "⚪"

        line = f"{score_emoji} *{title}*"
        if org:
            line += f" — {org}"
        lines.append(line)
        lines.append(f"  📊 Relevance: {score}  |  ✅ {eligibility}")
        if reason:
            lines.append(f"  💡 {_truncate(reason, 200)}")
        lines.append("")

    lines.append("⚠️ Always verify eligibility criteria on the official source.")
    return "\n".join(lines)
