"""
Google Sheets Connection & Non-Destructive Write/Read Test
Script location: tests/test_google_sheets_connection.py

This script verifies:
1. Environment variables and service account file detection (without exposing secrets).
2. Service account authentication via gspread and google-auth.
3. Spreadsheet retrieval using GOOGLE_SHEETS_ID and listing of existing worksheets.
4. Non-destructive write test in a dedicated, temporary test worksheet.
5. Read-back verification of the test value.
6. Safe deletion of only the temporary test worksheet (preserving all actual tabs).
"""

import sys
import os
import time
from pathlib import Path
from dotenv import load_dotenv

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load .env from project root
ENV_PATH = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=ENV_PATH)

import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

EXPECTED_TABS = {
    "Opportunities",
    "Sources",
    "User_Profile",
    "Notification_History",
    "Monitoring_Logs",
}

RESULTS = {}

def report(step_name, passed, detail=""):
    RESULTS[step_name] = (passed, detail)
    status_str = "✅ PASS" if passed else "❌ FAIL"
    print(f"[{status_str}] {step_name}: {detail}")

def main():
    print("=" * 70)
    print("  INDIA OPPORTUNITY RADAR — GOOGLE SHEETS CONNECTION TEST")
    print("=" * 70)

    # -------------------------------------------------------------
    # Step 1: Configuration & Environment Check
    # -------------------------------------------------------------
    sheets_id = os.getenv("GOOGLE_SHEETS_ID")
    creds_filename = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
    creds_path = PROJECT_ROOT / creds_filename

    # Fallback check if user or Windows appended .json twice
    if not creds_path.exists():
        fallback_path = PROJECT_ROOT / f"{creds_filename}.json"
        if fallback_path.exists():
            creds_path = fallback_path

    if not sheets_id:
        report("Config Check", False, "GOOGLE_SHEETS_ID is missing or empty in .env")
        return False
    else:
        # Mask spreadsheet ID partially for safety
        masked_id = sheets_id[:6] + "..." + sheets_id[-4:] if len(sheets_id) > 10 else "SET"
        report("Config Check", True, f"GOOGLE_SHEETS_ID is configured ({masked_id})")

    if not creds_path.exists():
        report("Credentials File Check", False, f"Credentials file not found at {creds_path.name}")
        return False
    else:
        report("Credentials File Check", True, f"Found credentials file: {creds_path.name}")

    # -------------------------------------------------------------
    # Step 2: Authentication Test
    # -------------------------------------------------------------
    client = None
    try:
        credentials = Credentials.from_service_account_file(str(creds_path), scopes=SCOPES)
        client = gspread.authorize(credentials)
        report("Authentication", True, "Successfully authenticated with Google Service Account")
    except Exception as e:
        report("Authentication", False, f"Authentication failed: {type(e).__name__} - {e}")
        return False

    # -------------------------------------------------------------
    # Step 3: Spreadsheet Access & Worksheet Listing
    # -------------------------------------------------------------
    spreadsheet = None
    existing_worksheets = []
    try:
        spreadsheet = client.open_by_key(sheets_id)
        existing_worksheets = [ws.title for ws in spreadsheet.worksheets()]
        report(
            "Spreadsheet Access",
            True,
            f"Opened spreadsheet '{spreadsheet.title}' with {len(existing_worksheets)} worksheet(s)"
        )
        print("\n  Existing Worksheets in Spreadsheet:")
        for idx, title in enumerate(existing_worksheets, 1):
            is_expected = "✓ expected" if title in EXPECTED_TABS else "  custom"
            print(f"    {idx}. {title:<25} ({is_expected})")
        print()

        # Check if the 5 required tabs exist
        missing_tabs = EXPECTED_TABS - set(existing_worksheets)
        if missing_tabs:
            print(f"  ℹ️ Note: Missing expected tabs: {list(missing_tabs)}")
        else:
            print("  ✅ All 5 expected worksheets are present in the spreadsheet.")

    except Exception as e:
        report("Spreadsheet Access", False, f"Could not access spreadsheet: {type(e).__name__} - {e}")
        return False

    # -------------------------------------------------------------
    # Step 4: Create Temporary Worksheet & Write Test
    # -------------------------------------------------------------
    temp_title = f"_temp_test_{int(time.time())}"
    temp_ws = None
    test_payload = "HARMBLESS_TEST_VALUE_OK_2026"

    try:
        # STRICT SAFETY GUARD: Ensure we never conflict with or modify actual tabs
        if temp_title in EXPECTED_TABS or not temp_title.startswith("_temp_test_"):
            raise ValueError(f"Safety violation: invalid temporary tab title '{temp_title}'")

        print(f"  Creating temporary test worksheet: '{temp_title}'...")
        temp_ws = spreadsheet.add_worksheet(title=temp_title, rows=2, cols=2)
        
        # Write harmless test value to cell A1
        temp_ws.update_acell("A1", test_payload)
        report("Write Test", True, f"Successfully wrote test payload into '{temp_title}' cell A1")

    except Exception as e:
        report("Write Test", False, f"Failed to write to temporary worksheet: {type(e).__name__} - {e}")

    # -------------------------------------------------------------
    # Step 5: Read-back Verification
    # -------------------------------------------------------------
    read_success = False
    if temp_ws is not None:
        try:
            read_value = temp_ws.acell("A1").value
            if read_value == test_payload:
                report("Read-back Test", True, f"Verified cell value matches test payload: '{read_value}'")
                read_success = True
            else:
                report("Read-back Test", False, f"Value mismatch: expected '{test_payload}', got '{read_value}'")
        except Exception as e:
            report("Read-back Test", False, f"Failed to read from temporary worksheet: {type(e).__name__} - {e}")
    else:
        report("Read-back Test", False, "Skipped because temporary worksheet was not created")

    # -------------------------------------------------------------
    # Step 6: Safe Cleanup (Delete ONLY Temporary Worksheet)
    # -------------------------------------------------------------
    if temp_ws is not None:
        try:
            # STRICT SAFETY GUARD: Verify before deletion
            current_title = temp_ws.title
            if current_title in EXPECTED_TABS or not current_title.startswith("_temp_test_"):
                raise ValueError(f"CRITICAL SAFETY ABORT: Attempted to delete protected worksheet '{current_title}'!")

            spreadsheet.del_worksheet(temp_ws)
            
            # Confirm deletion
            remaining = [ws.title for ws in spreadsheet.worksheets()]
            if current_title not in remaining:
                report("Cleanup", True, f"Safely deleted temporary worksheet '{current_title}'. Actual worksheets preserved intact.")
            else:
                report("Cleanup", False, f"Temporary worksheet '{current_title}' still appears in spreadsheet.")
        except Exception as e:
            report("Cleanup", False, f"Error deleting temporary worksheet: {type(e).__name__} - {e}")
    else:
        report("Cleanup", True, "No temporary worksheet was created to clean up")

    # -------------------------------------------------------------
    # Final Summary
    # -------------------------------------------------------------
    print("\n" + "=" * 70)
    print("  TEST SUMMARY")
    print("=" * 70)
    all_passed = all(status for status, _ in RESULTS.values())
    for step, (passed, detail) in RESULTS.items():
        icon = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {icon:<10} | {step:<25} | {detail}")
    print("=" * 70)

    if all_passed:
        print("\n🎉 ALL GOOGLE SHEETS CONNECTION & PERMISSION TESTS PASSED!")
        print("Your service account has full read, write, and worksheet management permissions on this spreadsheet.")
        return True
    else:
        print("\n⚠️ ONE OR MORE TESTS FAILED. Please review the error details above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
