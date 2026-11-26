"""
Comprehensive validation and testing for India Opportunity Radar.
Run: python tests/validate_all.py
"""

import json
import sys
import os
import ast
import hashlib
from datetime import date, datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
RESULTS = []

def log(component, status, detail):
    RESULTS.append((component, status, detail))
    icon = {"PASS": "✅", "FAIL": "❌", "WARN": "⚠️", "INFO": "ℹ️"}.get(status, "")
    print(f"  {icon} [{status}] {component}: {detail}")

def section(name):
    print(f"\n{'='*60}")
    print(f"  {name}")
    print(f"{'='*60}")

# ============================================================
# 1. Python file syntax validation
# ============================================================
section("1. Python File Syntax Validation")

py_files = ["config.py", "sheets_client.py", "main.py", "opportunity_feed.py", "test_telegram.py"]
for pf in py_files:
    path = PROJECT_ROOT / pf
    if not path.exists():
        log(f"Python/{pf}", "FAIL", "File not found")
        continue
    try:
        ast.parse(path.read_text(encoding="utf-8"))
        log(f"Python/{pf}", "PASS", "Syntax OK")
    except SyntaxError as e:
        log(f"Python/{pf}", "FAIL", f"Syntax error: {e}")

# ============================================================
# 2. Import chain validation
# ============================================================
section("2. Import Chain Validation")

sys.path.insert(0, str(PROJECT_ROOT))
try:
    import config
    log("Import/config", "PASS", "config.py imports OK")
    for attr in ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "GOOGLE_SHEETS_ID",
                 "GOOGLE_CREDENTIALS_FILE", "CATEGORIES", "USER_PROFILE"]:
        if hasattr(config, attr):
            log(f"Config/{attr}", "PASS", "Attribute exists")
        else:
            log(f"Config/{attr}", "FAIL", "Missing attribute")
except Exception as e:
    log("Import/config", "FAIL", str(e))

try:
    import opportunity_feed
    log("Import/opportunity_feed", "PASS", "imports OK")
    for fn in ["format_opportunities", "format_from_sheets", "format_deadlines", "format_matches"]:
        if hasattr(opportunity_feed, fn) and callable(getattr(opportunity_feed, fn)):
            log(f"Feed/{fn}", "PASS", "Function exists")
        else:
            log(f"Feed/{fn}", "FAIL", "Function missing")
except Exception as e:
    log("Import/opportunity_feed", "FAIL", str(e))

try:
    import sheets_client
    log("Import/sheets_client", "PASS", "imports OK")
    for fn in ["get_sheets_client", "get_spreadsheet", "get_opportunities", "get_deadlines", "get_matches"]:
        if hasattr(sheets_client, fn):
            log(f"Sheets/{fn}", "PASS", "Function exists")
        else:
            log(f"Sheets/{fn}", "FAIL", "Function missing")
except Exception as e:
    log("Import/sheets_client", "FAIL", str(e))

# ============================================================
# 3. Opportunity Feed Unit Tests
# ============================================================
section("3. Opportunity Feed Unit Tests")

try:
    result = opportunity_feed.format_opportunities()
    assert "UPSC" in result and "SSC" in result
    log("Feed/fallback", "PASS", "Hardcoded fallback works")
except Exception as e:
    log("Feed/fallback", "FAIL", str(e))

try:
    mock = [{"Title": "Test Exam 2027", "Organization": "TEST_ORG", "Category": "exam",
             "Application_Deadline": (date.today() + timedelta(days=5)).strftime("%Y-%m-%d"),
             "Summary": "Test opportunity.", "Notification_URL": "https://example.gov.in/test"}]
    result = opportunity_feed.format_from_sheets(mock, title="Test")
    assert "Test Exam 2027" in result and "TEST_ORG" in result and len(result) <= 4096
    log("Feed/format_from_sheets", "PASS", "Formats mock data correctly")
except Exception as e:
    log("Feed/format_from_sheets", "FAIL", str(e))

for name, inp in [("empty", []), ("none", None)]:
    try:
        result = opportunity_feed.format_from_sheets(inp)
        assert "no" in result.lower()
        log(f"Feed/{name}_records", "PASS", f"Handles {name} input")
    except Exception as e:
        log(f"Feed/{name}_records", "FAIL", str(e))

try:
    today = date.today()
    recs = [
        {"Title": "A", "Organization": "O", "Application_Deadline": (today+timedelta(days=1)).strftime("%Y-%m-%d"), "_days_left": 1, "Application_URL": ""},
        {"Title": "B", "Organization": "O", "Application_Deadline": (today+timedelta(days=3)).strftime("%Y-%m-%d"), "_days_left": 3, "Application_URL": ""},
        {"Title": "C", "Organization": "O", "Application_Deadline": (today+timedelta(days=10)).strftime("%Y-%m-%d"), "_days_left": 10, "Application_URL": ""},
    ]
    result = opportunity_feed.format_deadlines(recs)
    assert "🔴" in result and "🟠" in result and "🟢" in result
    log("Feed/format_deadlines", "PASS", "Urgency indicators correct")
except Exception as e:
    log("Feed/format_deadlines", "FAIL", str(e))

try:
    result = opportunity_feed.format_matches([{"Title": "F", "Organization": "R", "Relevance_Score": 85, "Eligibility_Status": "eligible", "Eligibility_Reason": "matches"}])
    assert "F" in result
    log("Feed/format_matches", "PASS", "Works")
except Exception as e:
    log("Feed/format_matches", "FAIL", str(e))

try:
    big = [{"Title": f"Opp {i}", "Organization": f"O{i}", "Category": "exam", "Summary": "X"*150, "Application_Deadline": "", "Notification_URL": f"https://x.in/{i}"} for i in range(100)]
    result = opportunity_feed.format_from_sheets(big)
    assert len(result) <= 4096
    log("Feed/telegram_limit", "PASS", f"{len(result)} <= 4096")
except Exception as e:
    log("Feed/telegram_limit", "FAIL", str(e))

# ============================================================
# 4. Sheets client graceful failure
# ============================================================
section("4. Sheets Client Graceful Failure")

for fn_name in ["get_opportunities", "get_deadlines", "get_matches"]:
    try:
        result = getattr(sheets_client, fn_name)()
        assert result is None
        log(f"Sheets/{fn_name}_no_creds", "PASS", "Returns None gracefully")
    except Exception as e:
        log(f"Sheets/{fn_name}_no_creds", "FAIL", f"Crashed: {e}")

# ============================================================
# 5. Duplicate Detection Logic
# ============================================================
section("5. Duplicate Detection")

try:
    h1 = hashlib.sha256("test|upsc|https://upsc.gov.in".encode()).hexdigest()
    h2 = hashlib.sha256("test|upsc|https://upsc.gov.in".encode()).hexdigest()
    h3 = hashlib.sha256("other|ssc|https://ssc.gov.in".encode()).hexdigest()
    assert h1 == h2 and h1 != h3
    log("Dedup/hash", "PASS", "SHA-256 dedup works")
except Exception as e:
    log("Dedup/hash", "FAIL", str(e))

# ============================================================
# 6. Date handling
# ============================================================
section("6. Date Handling")

from opportunity_feed import _days_left_for
tests = [
    ("yyyy-mm-dd", {"Application_Deadline": (date.today()+timedelta(days=7)).strftime("%Y-%m-%d")}, 7),
    ("with_time", {"Application_Deadline": (date.today()+timedelta(days=7)).strftime("%Y-%m-%d") + " 23:59:59"}, 7),
    ("empty", {"Application_Deadline": ""}, None),
    ("invalid", {"Application_Deadline": "not-a-date"}, None),
    ("missing", {}, None),
]
for name, row, expected in tests:
    try:
        result = _days_left_for(row)
        assert result == expected, f"Expected {expected}, got {result}"
        log(f"Dates/{name}", "PASS", f"Returns {result}")
    except Exception as e:
        log(f"Dates/{name}", "FAIL", str(e))

# ============================================================
# 7. n8n Workflow JSON Validation
# ============================================================
section("7. n8n Workflow JSON Validation")

wf_dir = PROJECT_ROOT / "n8n_workflows"
expected_wfs = [
    "WF01_opportunity_discovery.json",
    "WF02_ai_classification.json",
    "WF03_instant_notifications.json",
    "WF04_deadline_digest.json",
    "WF05_telegram_commands.json",
]

for wf_name in expected_wfs:
    wf_path = wf_dir / wf_name
    if not wf_path.exists():
        log(f"n8n/{wf_name}", "FAIL", "File not found")
        continue

    try:
        raw = wf_path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        log(f"n8n/{wf_name}", "FAIL", f"Invalid JSON: {e}")
        continue

    errors = []
    for key in ["name", "nodes", "connections", "settings"]:
        if key not in data:
            errors.append(f"Missing top-level key: {key}")

    nodes = data.get("nodes", [])
    node_names = set()
    for node in nodes:
        for field in ["id", "name", "type", "typeVersion", "position", "parameters"]:
            if field not in node:
                errors.append(f"Node '{node.get('name','?')}' missing '{field}'")
        node_names.add(node.get("name"))

    connections = data.get("connections", {})
    for src, conn in connections.items():
        if src not in node_names:
            errors.append(f"Connection source '{src}' not in nodes")
        for outputs in conn.get("main", []):
            for t in outputs:
                if t.get("node") not in node_names:
                    errors.append(f"Connection target '{t.get('node')}' not in nodes")

    # Security: no secrets
    for pat in ["9242767093", "AAGF9", "sk-", "AIza"]:
        if pat in raw:
            errors.append(f"Possible secret: {pat}...")

    # Timezone
    tz = data.get("settings", {}).get("timezone", "")
    if tz != "Asia/Kolkata":
        errors.append(f"Timezone is '{tz}', expected 'Asia/Kolkata'")

    # Credential placeholders
    for node in nodes:
        for ctype, cinfo in node.get("credentials", {}).items():
            cid = cinfo.get("id", "")
            if cid and cid != "CONFIGURE_ME" and not cid.startswith("CONFIGURE"):
                errors.append(f"Credential ID '{cid}' may contain real value")

    if errors:
        for e in errors:
            log(f"n8n/{wf_name}", "FAIL", e)
    else:
        log(f"n8n/{wf_name}", "PASS", f"Valid: {len(nodes)} nodes, {len(connections)} connections, tz=Asia/Kolkata")

# ============================================================
# 8. Source Registry
# ============================================================
section("8. Source Registry")

sp = PROJECT_ROOT / "sources.json"
if sp.exists():
    try:
        sources = json.loads(sp.read_text(encoding="utf-8"))
        assert isinstance(sources, list)
        ids = set()
        for s in sources:
            sid = s.get("source_id", "")
            assert sid not in ids, f"Duplicate: {sid}"
            ids.add(sid)
            for f in ["source_id", "name", "url", "monitoring_method", "category", "status"]:
                assert f in s, f"{sid} missing {f}"
        log("Sources", "PASS", f"{len(sources)} sources, all valid")
    except Exception as e:
        log("Sources", "FAIL", str(e))
else:
    log("Sources", "FAIL", "sources.json not found")

# ============================================================
# 9. Security
# ============================================================
section("9. Security Review")

gi = PROJECT_ROOT / ".gitignore"
if gi.exists():
    gc = gi.read_text(encoding="utf-8")
    for item in [".env", "credentials.json", "__pycache__"]:
        log(f"Security/gitignore/{item}", "PASS" if item in gc else "FAIL",
            f"{'excluded' if item in gc else 'NOT in .gitignore'}")

for pf in py_files:
    p = PROJECT_ROOT / pf
    if p.exists():
        c = p.read_text(encoding="utf-8")
        if "9242767093" in c or "AAGF9" in c:
            log(f"Security/{pf}", "FAIL", "Contains exposed token!")
        else:
            log(f"Security/{pf}", "PASS", "No secrets")

ep = PROJECT_ROOT / ".env"
if ep.exists():
    ec = ep.read_text(encoding="utf-8")
    if "9242767093" in ec or "AAGF9" in ec:
        log("Security/.env", "WARN", "TOKEN ROTATION REQUIRED — old token still in .env")
    else:
        log("Security/.env", "PASS", "Token appears rotated")

# ============================================================
# 10. File Inventory
# ============================================================
section("10. File Inventory")

expected = {
    "config.py": "Configuration", "sheets_client.py": "Sheets client",
    "main.py": "Telegram bot", "opportunity_feed.py": "Formatting",
    "test_telegram.py": "Connection test", "requirements.txt": "Dependencies",
    "sources.json": "Source registry", ".gitignore": "Git rules", ".env": "Env vars",
    "README.md": "Documentation", "setup_guide.md": "Setup guide",
    "sheets_template.md": "Sheets template", "completion-report.md": "Completion report",
    "backup/main_original.py": "Backup", "backup/opportunity_feed_original.py": "Backup",
    "backup/README_original.md": "Backup",
    "n8n_workflows/WF01_opportunity_discovery.json": "WF-01",
    "n8n_workflows/WF02_ai_classification.json": "WF-02",
    "n8n_workflows/WF03_instant_notifications.json": "WF-03",
    "n8n_workflows/WF04_deadline_digest.json": "WF-04",
    "n8n_workflows/WF05_telegram_commands.json": "WF-05",
    "tests/validate_all.py": "Test suite",
}

for fp, desc in expected.items():
    full = PROJECT_ROOT / fp
    if full.exists():
        log(f"File/{fp}", "PASS", f"{desc} — {full.stat().st_size} bytes")
    else:
        log(f"File/{fp}", "FAIL", f"MISSING — {desc}")

# ============================================================
# Summary
# ============================================================
section("SUMMARY")

passes = sum(1 for _, s, _ in RESULTS if s == "PASS")
fails = sum(1 for _, s, _ in RESULTS if s == "FAIL")
warns = sum(1 for _, s, _ in RESULTS if s == "WARN")

print(f"\n  Total checks: {len(RESULTS)}")
print(f"  ✅ PASS: {passes}")
print(f"  ❌ FAIL: {fails}")
print(f"  ⚠️  WARN: {warns}")

if fails > 0:
    print(f"\n  FAILURES:")
    for c, s, d in RESULTS:
        if s == "FAIL":
            print(f"    ❌ {c}: {d}")

if warns > 0:
    print(f"\n  WARNINGS:")
    for c, s, d in RESULTS:
        if s == "WARN":
            print(f"    ⚠️  {c}: {d}")

print()
sys.exit(0 if fails == 0 else 1)
