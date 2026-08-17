# Centro Sales Posting SOP — Oracle R&A (Reporting & Analytics)

Posting, verifying, reconciling, auditing, and exporting daily sales on the **live** Oracle Hospitality Reporting & Analytics (R&A) system (port 83, `.jsp`), with hard safety gates. Every step that could commit data to the live system or push exports is gated behind a printed recap and explicit human approval.

> **Scope of this document:** the **Oracle R&A system only** (Reporting & Analytics, `.jsp`, `http://80.190.83.61:83`). It does **not** cover the Oracle IM WebForms portal on port 80. The four-state machine below is the authoritative flow.

---

## 1. Purpose

Execute the end-of-day (EOD) sales audit and export cycle for a single `LOCATION_ID` and `BUSINESS_DATE` on the live Oracle R&A system.

- **System:** Oracle Hospitality Reporting & Analytics — `http://80.190.83.61:83` (Enterprise Back Office, `.jsp`, **port 83**).
- **Company Code:** `centro` (`ORACLE_RNA_CPNY`).
- **Cycle:** Four states with hard gates: **Verify Posting → Reconcile Variance → Exception Audit → EOD Standard Export**.
- **No state proceeds unless the preceding gate passes.**

---

## 2. Actors & Credentials

| Actor | Role |
|-------|------|
| **Human controller** | Approves printed recaps before **any** commit (alignment run, SFTP push). |
| **Automation agent** | Logs in, navigates frames, runs reports, computes diffs, screenshots, and — only after approval — clicks **Run Alignment** or **SFTP Push**. |

Credentials are read from environment variables **only**:

- `ORACLE_IM_USER` — Oracle R&A login username.
- `ORACLE_IM_PASS` — Oracle R&A login password.
- `ORACLE_RNA_CPNY` — Company code (fixed: `centro`).
- `ORACLE_RNA_URL` — optional override (defaults to `http://80.190.83.61:83`). **Verified: this is the live Oracle R&A (port 83, .jsp) endpoint.**

**Never print, log, or echo credentials.** The automation must reference the environment variables by name and never emit their values to stdout, logs, screenshots, or reports.

---

## 3. Input Variables (Pre-flight Gate)

Before anything is touched in the live system, **all** of the following must be present and valid:

| Variable | Format | Description |
|----------|--------|-------------|
| `LOCATION_ID` | string | Store identifier (e.g. `LOC_104`). |
| `BUSINESS_DATE` | `YYYYMMDD` | Target auditing date (e.g. `20260816`). |
| `POST_CUTOFF_TIME` | `HH:MM:SS` | Target local standard end of day (e.g. `03:00:00` for overnight audit). **Required input — consumed by the automation (see note).** |

> **Note:** `POST_CUTOFF_TIME` is a mandatory pre-flight input for audit scheduling. **Implemented:** the runner (`run_daily_sales_cycle.py`) forwards it to the post driver via `--cutoff`, and `oracle_sales_post.js` validates the `HH:MM:SS` format before any login (default `03:00:00`).

**Source-file reality check (Pre-flight Gate — hard stop):**

1. The sales source file(s) for this `LOCATION_ID` + `BUSINESS_DATE` **must exist** and be **REAL exports** from the POS / R&A system.
2. Synthetic, generated, fixture, or test files are **FORBIDDEN** for live posting. The automation must detect and refuse such files rather than proceed.
3. If any pre-condition fails → **Abort** (see §12): write incident log, exit 1.

---

## 4. Known R&A Quirks (Automation Must Handle)

1. **Search = `%term%` + Refresh.** Typing a term alone does nothing — wrap with `%` wildcards and click **Refresh**.
2. **Client-side pagination.** Grids return all rows in one read; do **not** loop over pages (looping duplicates/drops rows).
3. **Frames:** `sideMenu` (navigation) + `mainPortal.jsp` (report content). Every navigation targets `mainPortal.jsp`.
4. **Session ~20 min idle.** On timeout: **re-login and re-navigate** — never resume a stale form or assume a partially-filled report is valid.
5. **Default is DRY-RUN.** Login → navigate → run reports → screenshot → **STOP**. Real commits require the Confirmation Gate (§9.2).

---

## 5. State 1 — Posting Verification (Action Module 101)

**Objective:** Verify POS transactional and labor data have successfully completed transmission to the cloud database.

**Report:** `Admin Reports → Last Posting Report`

**Verification Steps:**

1. Retrieve **Posting Time** and **Business Date** columns for the target `LOCATION_ID`.
2. **Stalled condition:**
   ```
   if (Business Date != BUSINESS_DATE) AND (Current Time - Last Posting Time > 15 minutes):
       Flag posting as STALLED
   ```
3. Query **Current Posting Performance** section for queued/pending jobs.
4. Query master **Posting Report** (`Posting Date` section) for target `BUSINESS_DATE`:
   - `Count of Msg` > 0
   - `Msg Size (k)` > 0
5. **If STALLED:** Execute **Auto-Recovery Subroutine RTA-01** — restart local RTA Agent.
6. **Gate:** State 1 passes only when Business Date matches target AND both Count/Msg Size > 0 (or RTA-01 recovered and re-check passes).

---

## 6. State 2 — Variance Reconciliation (Action Module 102)

**Objective:** Cross-verify that transaction data aggregates perfectly across all reporting frameworks.

**Report:** `Daily Checklist Report` (`Daily Sales Checklist` section)

**Verification Matrix (Expected Variance = 0):**

| Comparison | Fields | Expected |
|------------|--------|----------|
| Revenue Center | `Dly Sales` == `FP Sales` | 0 |
| Employee | `Dly Sales` == `Emp Sales` | 0 |
| Menu Item | `Dly Sales` == `MI Sales` | 0 |

**Programmatic Validation Logic:**

```json
{
  "validation_rules": [
    { "field": "FP Sales Var", "expected": 0, "action_on_fail": "TRIGGER_SUBROUTINE_RECON_RVC" },
    { "field": "Emp Var",     "expected": 0, "action_on_fail": "TRIGGER_SUBROUTINE_RECON_EMP" },
    { "field": "MI Sls Var",  "expected": 0, "action_on_fail": "TRIGGER_SUBROUTINE_RECON_MI" }
  ]
}
```

**Auto-Reconciliation Subroutines (triggered on any non-zero variance):**

| Subroutine | Report | Purpose |
|------------|--------|---------|
| `RECON_RVC` | Revenue Center Sales Comparison: Transactions vs. Daily Report | Isolate specific revenue center showing discrepancy. |
| `RECON_EMP` | Employee Sales Comparison: Transactions vs. Daily Report | Isolate check-level entry discrepancies on individual servers. |
| `RECON_MI`  | Menu Item Sales Comparison: Transaction vs. Daily Report | Identify mismatched menu categories. |

**Gate:** State 2 passes only when **all three variances are 0** (or subroutines executed and re-check passes).

---

## 7. State 3 — Exception Audit (Action Module 103)

**Objective:** Identify database blocking exceptions, server runtime errors, or menu alignment overlaps preventing posting success.

### 7.1 Posting Exceptions Report — Severity Matrix

**Report:** `Posting Exceptions Report` (check `Severity` and `Exceptions Count`)

| Exception Class / Severity Code | Error Subtype | Root Cause | Hermes AI Resolution |
|---------------------------------|---------------|------------|----------------------|
| `SEV_WARNING` / `SEV_DATAINCONSISTENT` | Format Mismatch | Incorrectly entered fields | Write discrepancy log to Administrator Dashboard. |
| `SEV_MISSINGRESULTSET` / `SEV_ROWNOTFOUND` | Transaction Break | Missing local data links | Re-request transaction packet from local POS via RTA. |
| `SEV_ERROR` / `SEV_FATAL` | Engine Failure | Database commit block | Query `Posting Server Runtime Errors Report` to log errors, check server times, alert IT. |

### 7.2 Automated Menu Item Alignment Subroutine

**Symptom:** POS Menu item transactions split into duplicate rows due to local store modifications (e.g., "Co Cola" vs "Co-Cola").

**Mitigation Protocol:**

1. Navigate to **Admin → Warehouse → Alignment** (frames: `sideMenu` → `mainPortal.jsp`).
2. Extract unaligned items from the `Unaligned Menu Items Report`.
3. Validate/review extracted unaligned items before mapping.
4. Programmatically map each unaligned POS item reference to its corresponding parent **Enterprise Master Item**.
5. **Confirmation Gate (§9.2)** — human approves printed mapping recap.
6. Click **Run Alignment** to merge historical and active posted sales.

**Gate:** State 3 passes only when **Posting Exceptions Report shows zero exceptions** AND **no unaligned items remain** (or alignment committed and re-check passes).

---

## 8. State 4 — EOD Standard Export (Action Module 104)

**Objective:** Package the audited, clean day's sales into the standardized general ledger file structure.

**Trigger Condition:** State 1, State 2, and State 3 completed with validation confirmations.

**Orchestration Steps:**

1. System's automatic scheduler invokes **Standard Export**.
2. Compile all transaction tables into **ASCII Pipe (`|`)-delimited** records.
3. **Validate structural integrity of export components:**

| Component | Record | Required Content |
|-----------|--------|------------------|
| `CHDR` | Check Header | Target business date's check totals, tax totals, tip totals, employee references. |
| `CDTL` | Check Detail | Individual menu items, modifiers, discount types, workstations. |
| `TND` | Tender | Total cash, Direct Bill, comps, credit card tenders match audited checklist sums. |
| `TAX` | Tax | Collected tax matches expected local rate classifications. |
| `SUM` | Summary | Net sales, gross sales, table turn counts, total speed of service. |

4. Compress into single archive with nomenclature:
   ```
   GLExport_<LocationID>_<MMDDYY>.zip
   ```
   Example: `GLExport_LOC_104_081626.zip`
5. **Confirmation Gate (§9.2)** — human approves printed export recap (file list, byte counts, checksums).
6. **Secure Push:** Upload ZIP to corporate SFTP directory (or designated accounting email).
7. **Confirm success** via `Import Export Log Report`:
   - `Stat` = success
   - `Man.Init` = No (automatic execution)

**Gate:** State 4 passes only when SFTP push confirmed AND Import Export Log shows success.

> **State 4 export automation: future work (manual export/SFTP for now).** The runner's post-validation read-back (SOP §9.3, `oracle_sales_validate.js`) verifies posted totals only — it does **not** perform the EOD Standard Export (CHDR/CDTL/TND/TAX/SUM → `GLExport` zip → SFTP push). Until automated, steps 1-7 above are executed manually by the operator.

---

## 9. Hard Gates (Must Appear Verbatim)

### 9.1 Pre-flight Gate
**LOCATION_ID, BUSINESS_DATE, POST_CUTOFF_TIME present; source files REAL not synthetic.**
If any check fails → **Abort** (stop clean, incident log, exit 1).
Exit codes: **1** = pre-flight abort (invalid inputs, source missing/unreadable, normalization failure); **2** = pre-flight synthetic-data refusal — filename or content markers/banner detected; the runner exits 2 before any login or commit.

### 9.2 Confirmation Gate
**Default is DRY-RUN: login → navigate → run reports → screenshot → STOP (no commit). Real posting requires BOTH (a) the explicit `--confirm` flag AND (b) a printed totals recap that a human has reviewed and approved. Without both, no Run Alignment click, no SFTP push, no commit is ever issued.**

> **Implemented:** the post driver (`oracle_sales_post.js`) now implements `--confirm` — it performs the commit remediation (Run Alignment / RTA restart) after printing the recap. It is still gated by the operator: `--confirm` alone is not sufficient (see below). The validator (`oracle_sales_validate.js`) remains strictly read-only and has no commit flag.

In practice:
- Dry-run executes every step exactly as live would, captures screenshots, and halts — leaving forms uncommitted.
- The `--confirm` flag alone is **not** sufficient. The human must also read and approve the printed recap for the scope/date being committed.
- Only with the flag present **and** the recap approved does the agent proceed to click **Run Alignment** or **SFTP Push**.

### 9.3 Post-validation Gate
After any commit (alignment run or SFTP push), verify by reading back:
1. Re-run the relevant report (Alignment status, Import Export Log).
2. Diff the read-back against the source totals/computed values.
3. **Tolerance rule:** any **non-zero difference** is an **escalation** — never a silent pass. Zero diff is the only acceptable outcome.

### 9.4 Escalation Gate
On any validation mismatch, posting failure, or exception that cannot be auto-resolved:
Generate a JSON webhook per playbook §4 schema:

```json
{
  "timestamp": "2026-08-17T01:46:51-07:00",
  "location_id": "LOC_104",
  "audit_date": "20260816",
  "current_state": "Variance_Reconciliation_Fault",
  "diagnostics": {
    "fp_sales_variance": "124.50",
    "emp_sales_variance": "0.00",
    "mi_sales_variance": "124.50",
    "posting_exception": "SEV_DATAINCONSISTENT"
  },
  "suggested_action": "Execute Menu Item Alignment mapping for LOC_104. Unaligned items identified in standard report: Unaligned Menu Items."
}
```

### 9.5 Abort Gate
**Mid-run failure → stop clean, incident log, exit 1.**
- Do not retry automatically.
- Do not post compensating entries.
- Do not mark the day as validated.
- Write incident log to `03_Analysis/Sales_Validation/` with: scope, date, booked document number (if any), source vs. booked totals (diff), audit-trail entries, error/mismatch encountered.

---

## 10. Audit-Trail Rule (Centro AGENTS.md Mandate)

Every change — every posted value, every alignment mapping, every correction, every export — must be recorded with three fields:

- **Original value** (what was there before, or the source value).
- **New value** (what it became).
- **Reason** (why the change was made).

This applies to posting, read-back diffs, alignment commits, and export validation. The audit log is written as structured entries (e.g., JSON lines) so each change is traceable back to its source file and to the human approval. **Never alter a value without logging all three fields.**

---

## 11. Rollback & Safety (What to Do When Wrong Values Are Posted)

Oracle R&A does **not** expose a one-click "undo" for a committed alignment or export. Do **not** fabricate a rollback or invent an "unpost" path the system does not support.

If wrong values were committed:

1. **Stop immediately.** Do not attempt further commits to "balance it out."
2. **Flag and document** — record the action (alignment run / export), the wrong values, and what they should have been (audit-trail format per §10).
3. **Correction path** is one of:
   - A **reversing / amending entry** posted through the same module (only if the controller directs it), or
   - Explicit **controller instruction** on how to correct (may involve Oracle support or formal period adjustment).
4. Escalate per §9.4. Do not guess the correction; flag it.

---

## 12. Escalation Summary (Quick Reference)

| Trigger | Action |
|---------|--------|
| Pre-flight fails | Abort: incident log, exit 1. |
| Pre-flight: synthetic/test data refused | Abort: incident log, exit 2 (runner) — no login, no commit. |
| State 1 stalled & RTA-01 fails | Escalation webhook (State=Posting_Verification_Stalled). |
| State 2 variance > 0 after subroutines | Escalation webhook (State=Variance_Reconciliation_Fault). |
| State 3 exceptions persist after alignment | Escalation webhook (State=Exception_Audit_Fault). |
| State 4 export validation fails | Escalation webhook (State=EOD_Export_Fault). |
| Post-validation diff ≠ 0 | Escalation webhook (State=Post_Validation_Mismatch). |
| Any mid-run exception | Abort: incident log, exit 1. |

Validation is only **"pass"** when all four states complete, all read-back diffs are exactly zero, and the audit log is complete.