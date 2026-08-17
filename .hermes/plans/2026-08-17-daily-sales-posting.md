# Plan: Daily Sales Posting, Confirmation & Validation (Live Oracle R&A)

Created: 2026-08-17 | Executor: subagent-driven-development | System: LIVE Oracle R&A

## Mission
Automate the daily sales cycle on the live **Oracle Hospitality Reporting & Analytics** system (port 83, .jsp): **verify posting → reconcile variance → audit exceptions → EOD standard export**, with hard gates. Authoritative spec: `05_Documents/Centro_Sales_Posting_Playbook.md` (user-supplied, machine-readable, state machine: Verify → Reconcile → Error Audit → Export). No synthetic data may ever be posted or exported to production.

## System facts (authoritative)
- R&A sales portal: port 83 (`.jsp`) on host 80.190.83.61 — NOT the IM system (port 80 `.aspx`).
- Input vars: `LOCATION_ID`, `BUSINESS_DATE` (YYYYMMDD), `POST_CUTOFF_TIME` (e.g. 03:00:00).
- Reports: Last Posting Report; Daily Checklist Report (Dly Sales == FP Sales == Emp Sales == MI Sales, variance 0); Posting Exceptions Report; Import Export Log Report.
- EOD export: pipe-delimited CHDR/CDTL/TND/TAX/SUM records → `GLExport_<LocationID>_<MMDDYY>.zip` → SFTP push → confirm via Import Export Log.
- Login creds via env `ORACLE_IM_USER` / `ORACLE_IM_PASS` (in `C:/Users/Ahmad/AppData/Local/hermes/.env`); never print creds.
- UI quirks (both portals): search = `%term%` + Refresh; grids client-side paginated; session ~20 min idle.
- Source sales files: `02_Operations/Sales/Centro_Sales_<Scope>_<YYYY-MM>.xlsx` (currently SYNTHETIC — blocked from production).
- Node/Playwright: skill dir `C:\Users\Ahmad\AppData\Local\hermes\profiles\centro_ops\skills\restaurant\oracle-im\scripts\`.
- Workspace venv: `C:/Users/Ahmad/OneDrive - Qutaifan/.venv/Scripts/python.exe` (Py 3.11).

## Gates (Pre-flight, Confirmation, Post-validation, Escalation, Abort)
- **Pre-flight**: input vars present; business date valid; source files exist and are REAL (synthetic → refuse).
- **Confirmation**: dry-run default; `--confirm` + printed recap required before any posting/export/SFTP action.
- **Post-validation**: read-back reports (posting time/business date/msg counts, checklist variances == 0, exceptions count) and diff vs source.
- **Escalation**: any variance > 0 or exception found → alert payload per playbook §4 (JSON webhook schema) + log; never silent pass.
- **Abort**: mid-run failure → stop clean, incident log, exit 1, no partial posts/exports.

## Tasks (each 2-5 min focused; files do not overlap)
1. **T1** `05_Documents/Centro_Sales_Posting_SOP.md` — SOP of the playbook's 4-state machine (verify → reconcile → exceptions → EOD export) with gates, escalation payload, audit-trail rule. (Retargeted to R&A after first draft; fix via review loop.)
2. **T2** skill scripts `oracle_sales_post.js` — R&A driver: Last Posting Report verification, Daily Checklist reconciliation, Exceptions audit; dry-run default; `--confirm` gate; audit JSONL. (Steered in-flight.)
3. **T3** skill scripts `oracle_sales_validate.js` — read-back R&A reports (posting/checklist/exceptions) vs source; PASS/FAIL/BLOCKED; report to `03_Analysis/Sales_Validation/`. (Steered in-flight.)
4. **T4** workspace `scripts/run_daily_sales_cycle.py` — orchestrates playbook states 1-4 with gates; refuses synthetic sources; alert payload per playbook §4; audit log.

## Acceptance
- All 4 artifacts exist and `node --check` / py syntax pass.
- T2+T3 dry-runs execute against live portal READ-ONLY (no Book).
- T4 refuses synthetic sales files; full pipeline demonstrable with a dummy REAL-flagged file in dry-run.
