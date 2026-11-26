# India Opportunity Radar — Google Sheets Template

Create a new Google Spreadsheet named **India Opportunity Radar** and set up these 5 tabs.

---

## Tab 1: Opportunities

Paste these headers into **Row 1** (cells A1 through Y1):

```
ID | Title | Organization | Category | Description | Qualification | Age_Criteria | Location | Opening_Date | Application_Deadline | Exam_Date | Notification_URL | Application_URL | Publication_Date | Source_ID | Status | Priority | Relevance_Score | Eligibility_Status | Eligibility_Reason | Summary | Date_Found | Hash | Notified | Last_Notified_Date
```

**Column details:**

| Column | Field | Format | Example |
|--------|-------|--------|---------|
| A | ID | OPP-YYYYMMDD-XXXX | OPP-20261121-a3f1 |
| B | Title | Text | Junior Engineer Examination, 2026 |
| C | Organization | Text | SSC |
| D | Category | exam / job / internship / scholarship / fellowship / programme | exam |
| E | Description | Text | Full description of the opportunity |
| F | Qualification | Text | Graduate in Engineering |
| G | Age_Criteria | Text | 18-32 years |
| H | Location | Text | India |
| I | Opening_Date | YYYY-MM-DD | 2026-11-01 |
| J | Application_Deadline | YYYY-MM-DD | 2026-12-31 |
| K | Exam_Date | YYYY-MM-DD | 2027-03-15 |
| L | Notification_URL | URL | https://ssc.gov.in/notice/je-2026 |
| M | Application_URL | URL | https://ssc.gov.in/apply |
| N | Publication_Date | YYYY-MM-DD | 2026-11-15 |
| O | Source_ID | SRC-XXX | SRC-002 |
| P | Status | new / active / expired / closed | active |
| Q | Priority | high / medium / low | medium |
| R | Relevance_Score | 0-100 | 75 |
| S | Eligibility_Status | eligible / possibly_eligible / not_eligible / insufficient_info | possibly_eligible |
| T | Eligibility_Reason | Text | B.Com student; this exam requires engineering degree |
| U | Summary | Text | AI-generated 2-3 sentence summary |
| V | Date_Found | YYYY-MM-DD HH:MM:SS | 2026-11-21 14:30:00 |
| W | Hash | SHA-256 hex string | (auto-generated for deduplication) |
| X | Notified | yes / no | no |
| Y | Last_Notified_Date | YYYY-MM-DD HH:MM:SS | 2026-11-21 15:00:00 |

**Recommended formatting:**
- Freeze Row 1 on this tab.
- Add Data Validation dropdowns on column D (Category), P (Status), Q (Priority), S (Eligibility_Status), X (Notified).
- Conditional formatting on column J (Application_Deadline): Red if ≤3 days away, Orange if ≤7, Yellow if ≤14.

---

## Tab 2: Sources

Paste these headers into **Row 1** (cells A1 through J1):

```
Source_ID | Name | URL | Monitoring_Method | Category | Check_Frequency | Last_Checked | Status | robots_txt_ok | Notes
```

Pre-fill with these rows:

| Source_ID | Name | URL | Monitoring_Method | Category | Check_Frequency | Status | robots_txt_ok | Notes |
|-----------|------|-----|-------------------|----------|-----------------|--------|---------------|-------|
| SRC-001 | UPSC What's New | https://www.upsc.gov.in/whats-new | webpage_html | exam | 6 hours | active | unchecked | CSS selectors need live verification |
| SRC-002 | SSC Notice Board | https://ssc.gov.in/ | webpage_html | exam | 6 hours | active | unchecked | May use dynamic content loading |
| SRC-003 | IBPS Notifications | https://www.ibps.in/ | webpage_html | exam | 6 hours | active | unchecked | CRP updates and notifications |
| SRC-004 | NTA Exam Notices | https://nta.ac.in/ | webpage_html | exam | 6 hours | active | unchecked | National Testing Agency |
| SRC-005 | National Scholarship Portal | https://scholarships.gov.in/ | webpage_html | scholarship | 12 hours | active | unchecked | Government scholarship schemes |
| SRC-006 | National Career Service | https://www.ncs.gov.in/ | webpage_html | job | 12 hours | active | unchecked | Government job portal |
| SRC-007 | UGC Fellowships | https://www.ugc.gov.in/ | webpage_html | fellowship | 24 hours | active | unchecked | Fellowship and scholarship circulars |
| SRC-008 | MyGov Opportunities | https://www.mygov.in/ | webpage_html | mixed | 12 hours | active | unchecked | Citizen engagement platform |
| SRC-009 | AICTE Internships | https://internship.aicte-india.org/ | webpage_html | internship | 12 hours | active | unchecked | AICTE internship portal |
| SRC-010 | ICAI Updates | https://www.icai.org/ | webpage_html | mixed | 12 hours | active | unchecked | Relevant for finance/accounting students |

---

## Tab 3: User_Profile

This tab uses a simple key-value format. Paste these into **columns A and B**:

| Field (A) | Value (B) |
|-----------|-----------|
| Name | *(your name)* |
| Education | B.Com (Hons.) |
| Year | 2nd year |
| Country | India |
| Interests | Finance, Accounting, Data Analytics, AI, FinTech |
| Telegram_Chat_ID | *(your numeric chat ID)* |
| Categories_Subscribed | exam, job, internship, scholarship, fellowship, programme |

---

## Tab 4: Notification_History

Paste these headers into **Row 1** (cells A1 through G1):

```
Notification_ID | Opportunity_ID | Type | Sent_At | Chat_ID | Status | Message_Preview
```

| Column | Field | Values |
|--------|-------|--------|
| A | Notification_ID | Auto-generated (NOTIF-..., DIGEST-..., DL-...) |
| B | Opportunity_ID | References Opportunities.ID |
| C | Type | instant / digest / deadline_today / deadline_1d / deadline_3d / deadline_7d / deadline_14d |
| D | Sent_At | YYYY-MM-DD HH:MM:SS |
| E | Chat_ID | Telegram chat ID |
| F | Status | sent / failed |
| G | Message_Preview | First 100 characters of the sent message |

---

## Tab 5: Monitoring_Logs

Paste these headers into **Row 1** (cells A1 through H1):

```
Log_ID | Source_ID | Source_Name | Timestamp | Status | Items_Found | New_Items | Error_Message
```

| Column | Field | Values |
|--------|-------|--------|
| A | Log_ID | Auto-generated (LOG-...) |
| B | Source_ID | References Sources.Source_ID |
| C | Source_Name | Human-readable source name |
| D | Timestamp | YYYY-MM-DD HH:MM:SS |
| E | Status | success / partial / error |
| F | Items_Found | Number of items found in this check |
| G | New_Items | Number of new (non-duplicate) items |
| H | Error_Message | Error details if Status is error; empty otherwise |

---

## After Setup

1. Note the **Spreadsheet ID** from the URL: `https://docs.google.com/spreadsheets/d/SPREADSHEET_ID_HERE/edit`
2. Share the spreadsheet with your Google service account email (Editor access).
3. Add the Spreadsheet ID to your `.env` file as `GOOGLE_SHEETS_ID`.
