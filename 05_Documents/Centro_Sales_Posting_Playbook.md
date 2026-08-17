# Hermes AI Agentic Playbook: Daily Sales Posting, Auditing, and EOD Export Workflow

This play-book serves as a machine-readable, agentic execution specification for **Hermes AI**. It details the automated steps, trigger definitions, programmatic validation steps, state transitions, and exception resolution routines to audit and verify Oracle Hospitality sales posting and end-of-day (EOD) standard exports.

---

## 1. Playbook Metadata & Environment Context
* **System Target:** Oracle Hospitality Reporting and Analytics (Enterprise Back Office)
* **Agent Role:** Oracle Back-Office Automation Controller (Hermes AI)
* **Task Type:** Sequential Scheduled Daemon / Action-Response State Machine
* **Interval Trigger:** Run at **EOD (End of Day)** after local terminal closing, with active 15-minute intervals monitored during the operating window [321].
* **Input Context Variables:**
  * `LOCATION_ID` (Store identifier) [261]
  * `BUSINESS_DATE` (Target auditing date, format: `YYYYMMDD`) [172]
  * `POST_CUTOFF_TIME` (Target local standard end of day, e.g., `03:00:00` for overnight audit)

---

## 2. Global State Machine Flowchart (High-Level)
```
[Start EOD Audit] 
       │
       ▼
[State 1: Verify Posting] ──(Timeout / Pending)──► [Restart RTA / Alert Admin]
       │ (Success)
       ▼
[State 2: Reconcile Variance] ──(Var > 0)────────► [Isolate Guest Check / Emp Check]
       │ (Var == 0)
       ▼
[State 3: Error Log Audit] ───(Errors Found)──► [Resolve Menu Alignment / Log Server Error]
       │ (No Errors)
       ▼
[State 4: EOD standard Export] ──(Checksum Ok)──► [SFTP Push to GL & AP / Terminate]
```

---

## 3. Playbook Action Modules (Step-by-Step Execution Plan)

### Action Module 101: Posting Status Verification (State 1)
* **Objective:** Programmatically verify that POS transactional and labor data have successfully completed transmission to the cloud database [19, 20].
* **API / Report Query:** Run the `Last Posting Report` (`Admin Reports -> Last Posting Report`) [20, 261].
* **Verification Steps:**
  1. Retrieve the **Posting Time** and **Business Date** columns for the target `LOCATION_ID` [20].
  2. **Condition Check:**
     * `if (Business Date != Target Business Date) AND (Current Time - Last Posting Time > 15 minutes)`: Flag posting as **STALLED**.
  3. Query the **Current Posting Performance** section of the report to check for queued or pending jobs [20].
  4. Query the master `Posting Report` (`Posting Date` section) to check the target `BUSINESS_DATE` payload [20]:
     * Verify `Count of Msg` > 0 [20, 171].
     * Verify `Msg Size (k)` > 0 [20, 171].
  5. If stalled, execute **Auto-Recovery Subroutine RTA-01** (Restart local RTA Agent) [261].

---

### Action Module 102: Ledger Balance & Variance Reconciliation (State 2)
* **Objective:** Cross-verify that transaction data aggregates perfectly across all reporting frameworks [21].
* **API / Report Query:** Run `Daily Checklist Report` (`Daily Sales Checklist` section) [21].
* **Verification Matrix (Expected Variance = 0) [21]:**
  * `Dly Sales` == `FP Sales` [21, 156] (Daily Sales Total vs Fixed-Period 15-Min Interval Sales [21])
  * `Dly Sales` == `Emp Sales` [21] (Daily Sales Total vs Employee-reported Sales [21])
  * `Dly Sales` == `MI Sales` [21] (Daily Sales Total vs Menu Item-level Sales [21])
* **Programmatic Validation Logic:**
  ```json
  {
    "validation_rules": [
      {
        "field": "FP Sales Var",
        "expected": 0,
        "action_on_fail": "TRIGGER_SUBROUTINE_RECON_RVC"
      },
      {
        "field": "Emp Var",
        "expected": 0,
        "action_on_fail": "TRIGGER_SUBROUTINE_RECON_EMP"
      },
      {
        "field": "MI Sls Var",
        "expected": 0,
        "action_on_fail": "TRIGGER_SUBROUTINE_RECON_MI"
      }
    ]
  }
  ```
* **Auto-Reconciliation Subroutines:**
  * **`TRIGGER_SUBROUTINE_RECON_RVC`:** Execute `Revenue Center Sales Comparison: Transactions vs. Daily Report` to isolate the specific revenue center showing the discrepancy [21, 52].
  * **`TRIGGER_SUBROUTINE_RECON_EMP`:** Execute `Employee Sales Comparison: Transactions vs. Daily Report` to isolate check-level entry discrepancies on individual servers [21, 52].
  * **`TRIGGER_SUBROUTINE_RECON_MI`:** Execute `Menu Item Sales Comparison: Transaction vs. Daily Report` [52] to identify mismatched menu categories.

---

### Action Module 103: Fault Detection & Alignment Remediations (State 3)
* **Objective:** Identify database blocking exceptions, server runtime errors, or menu alignment overlaps preventing posting success [22].
* **API / Report Query:** Run `Posting Exceptions Report` and check `Severity` and `Exceptions Count` [22].
* **Fault-Response Matrix [22]:**
  | Exception Class / Severity Code | Error Subtype | Root Cause Actionable | Hermes AI Resolution Subroutine |
  | :--- | :--- | :--- | :--- |
  | `SEV_WARNING` / `SEV_DATAINCONSISTENT` | Format Mismatch | Incorrectly entered fields | Write discrepancy log to Administrator Dashboard [22]. |
  | `SEV_MISSINGRESULTSET` / `SEV_ROWNOTFOUND` | Transaction Break | Missing local data links | Re-request transaction packet from local POS via RTA [22]. |
  | `SEV_ERROR` / `SEV_FATAL` | Engine Failure | Database commit block | Query `Posting Server Runtime Errors Report` to log errors, check server times, and alert IT [22]. |

* **Automated Menu Item Alignment Subroutine [22]:**
  * **Symptom:** POS Menu item transactions are split into duplicate rows due to local store modifications (e.g., "Co Cola" vs "Co-Cola") [22].
  * **Mitigation Protocol:**
    1. Navigate to **Admin -> Warehouse -> Alignment** [22].
    2. Extract unaligned items from the `Unaligned Menu Items Report` [51].
    3. Programmatically map the unaligned POS item reference to its corresponding parent **Enterprise Master Item** [22, 230].
    4. Trigger alignment commit: Click **Run Alignment** to merge historical and active posted sales [22].

---

### Action Module 104: Standard Export Orchestration (State 4)
* **Objective:** Package the audited, clean day's sales into the standardized general ledger file structure [23, 274].
* **Trigger Condition:** State 1, State 2, and State 3 completed with validation confirmations.
* **Orchestration Steps:**
  1. The system's automatic scheduler invokes the **Standard Export** [23, 274].
  2. Compile all transaction tables into ASCII Pipe ("|")-delimited records [23, 276].
  3. Validate structural integrity of the export components [23, 277]:
     * `CHDR` (Check Header Record) [23, 277]: Must contain the target business date's check totals, tax totals, tip totals, and employee references [296, 297, 298].
     * `CDTL` (Check Detail Record) [23, 277]: Must map individual menu items, modifiers, discount types, and workstations [299, 300, 301, 302].
     * `TND` (Tender Records) [23, 277]: Ensure total cash, Direct Bill, comps, and credit card tenders match audited checklist sums [111, 285, 286].
     * `TAX` (Tax Records) [23, 277]: Confirm collected tax matches expected local rate classifications [286, 287].
     * `SUM` (Summary Record) [277]: Net sales, gross sales, table turn counts, and total speed of service [280, 281, 282].
  4. Compress the files into a single structured archive using the following nomenclature [23, 276]:
     * `GLExport_Location ID_MMDDYY.zip`
  5. **Secure Push:** Upload the ZIP archive to the Cloud Services corporate SFTP directory or distribute to the designated accounting email destination [23, 274].
  6. Confirm success via the `Import Export Log Report` (Check for success status `Stat` and automatic execution type `Man. Init = No`) [177].

---

## 4. Hermes AI Exception Alerting Schema
If manual intervention is required, Hermes AI should generate an alarm webhook containing the following JSON packet:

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

---
**Sources Referenced:**
* `All notes 8/16/2026` (Oracle Hospitality Sales Posting and Auditing Procedures) [19]
* `e70169.pdf` (Oracle Hospitality Reporting and Analytics User Guide) [224, 225, 226]
* `e65823.pdf` (Oracle Hospitality Reporting and Analytics Advanced User Guide) [51, 52, 53, 54, 55]
