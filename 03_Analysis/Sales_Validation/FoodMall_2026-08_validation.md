# Sales Posting Validation — FoodMall

- **Timestamp:** 2026-08-17T09:29:46.048Z
- **System:** Oracle Hospitality Reporting & Analytics (port 83)
- **Verdict:** **BLOCKED**
- **Source file:** `test_source.csv`
- **Scope:** FoodMall
- **Location (R&A):** FoodMall
- **Business date:** 20260801 (period —)
- **Source lines:** 2  ·  **Source Qty:** 15.000  ·  **Source NetSalesJOD:** 75.000

## Verdict

**BLOCKED** — Could not discover/access the following System Administration reports: Last Posting Report, Daily Checklist Report, Posting Exceptions Report. The user-facing "More Reports" catalog does not list them and the Portal Reports "Admin Reports" list renders empty for this user (likely lacks the Portal Administration role), so their numeric reportIDs are undiscoverable. Provide explicit report IDs via CLI (--report-last-posting/--report-checklist/--report-exceptions) or env (ORACLE_RNA_REPORT_LAST_POSTING / ORACLE_RNA_REPORT_CHECKLIST / ORACLE_RNA_REPORT_EXCEPTIONS).

## Blocked — reason

Could not discover/access the following System Administration reports: Last Posting Report, Daily Checklist Report, Posting Exceptions Report. The user-facing "More Reports" catalog does not list them and the Portal Reports "Admin Reports" list renders empty for this user (likely lacks the Portal Administration role), so their numeric reportIDs are undiscoverable. Provide explicit report IDs via CLI (--report-last-posting/--report-checklist/--report-exceptions) or env (ORACLE_RNA_REPORT_LAST_POSTING / ORACLE_RNA_REPORT_CHECKLIST / ORACLE_RNA_REPORT_EXCEPTIONS).

## State 1 — Posting Status (Last Posting Report)

_(not read — report not available)_

## State 2 — Variance Reconciliation (Daily Checklist Report)

_(not read — report not available)_

## Per-PLU diff

_(no per-PLU rows — system did not report per-PLU quantities for this period)_

## State 3 — Exception Audit (Posting Exceptions Report)

_(not read — report not available)_

## System document references found

_(none)_
