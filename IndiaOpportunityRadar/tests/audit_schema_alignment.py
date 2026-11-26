import re
from pathlib import Path

# Headers from sheets_template.md
expected_opp_cols = [
    "ID", "Title", "Organization", "Category", "Description", "Qualification",
    "Age_Criteria", "Location", "Opening_Date", "Application_Deadline", "Exam_Date",
    "Notification_URL", "Application_URL", "Publication_Date", "Source_ID", "Status",
    "Priority", "Relevance_Score", "Eligibility_Status", "Eligibility_Reason",
    "Summary", "Date_Found", "Hash", "Notified", "Last_Notified_Date"
]

print(f"Total expected Opportunities columns: {len(expected_opp_cols)}")
for i, col in enumerate(expected_opp_cols):
    print(f"  Col {chr(65+i)}: {col}")

# Check python sheets_client.py & opportunity_feed.py
py_code = Path(r"c:\Users\praty\IndiaOpportunityRadar\sheets_client.py").read_text(encoding="utf-8")
feed_code = Path(r"c:\Users\praty\IndiaOpportunityRadar\opportunity_feed.py").read_text(encoding="utf-8")

print("\nVerifying field accesses in Python code:")
for col in ["Status", "Category", "Application_Deadline", "Eligibility_Status", "Relevance_Score", "Title", "Organization", "Summary", "Description", "Notification_URL", "Application_URL"]:
    found = col in py_code or col in feed_code
    print(f"  - {col}: {'✅ Present in Python code' if found else '⚠️ Not directly referenced'}")
