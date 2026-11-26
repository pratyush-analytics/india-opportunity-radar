"""Small, manually curated starter feed from official recruitment sources.

Update this file when you verify new notices. Dates describe the notice/listing,
not a promise that applications are open. Always check the official page.
"""

from datetime import date

REVIEWED_ON = date(2026, 10, 28)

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
    """Return a Telegram-friendly list, optionally filtered by category."""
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
    lines.append("Confirm eligibility, deadlines, and application status on the official source before applying.")
    return "\n".join(lines)
