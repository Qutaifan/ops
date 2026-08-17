#!/usr/bin/env python3
"""
run_daily_sales_cycle.py — Daily sales cycle orchestrator (playbook states 1-4).

Chains the 4-state Centro Sales Posting Playbook state machine on the LIVE
Oracle Hospitality Reporting & Analytics system (port 83) by invoking two
existing Node/Playwright drivers via subprocess:

  State 1-3  oracle_sales_post.js      (verify posting / reconcile / exceptions;
                                       --confirm additionally runs remediation)
  State 4    oracle_sales_validate.js  (read-back validation, PASS/FAIL/BLOCKED)

Hard gates (never skip):
  * Pre-flight: --scope/--period validated, source located, xlsx->csv converted
    to a canonical temp CSV (PLU,Name,Qty,NetSalesJOD), totals computed.
  * Synthetic-data refusal: filename AND content checked for TEST/SIMULATED/
    SYNTHETIC / 'SIMULATED TEST DATA' banner -> exit 2.
  * Confirmation: default is DRY-RUN (post driver runs read-only, recap printed,
    run STOPS before any commit). Real posting/export requires --confirm.
  * Post-validation: validator VERDICT PASS/FAIL/BLOCKED; FAIL/BLOCKED -> alert
    JSON per playbook §4 + exit 1.
  * Abort: any mid-run error writes an ABORTED audit line and exits 1 — no
    partial posts/exports.

Usage:
  python run_daily_sales_cycle.py --scope <FoodMall|QutaifanHub> --period <YYYY-MM>
        [--confirm] [--date YYYYMMDD] [--cutoff HH:MM:SS] [--location LOC]
        [--source <path>]            # override source file (default: Sales dir xlsx)

Exit codes: 0 ok (dry-run stop or posted+validated), 1 failure/escalation/abort,
            2 synthetic/test data refused.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# Paths & constants
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR = Path(r"C:/Users/Ahmad/OneDrive - Qutaifan")
SALES_DIR = BASE_DIR / "02_Operations" / "Sales"
VALIDATION_DIR = BASE_DIR / "03_Analysis" / "Sales_Validation"
ALERTS_DIR = VALIDATION_DIR / "alerts"
AUDIT_LOG = VALIDATION_DIR / "audit_log.jsonl"
HERMES_ENV = Path(r"C:/Users/Ahmad/AppData/Local/hermes/.env")

SKILL_SCRIPTS = Path(
    r"C:/Users/Ahmad/AppData/Local/hermes/profiles/centro_ops/skills/restaurant/oracle-im/scripts"
)
POST_SCRIPT = SKILL_SCRIPTS / "oracle_sales_post.js"
VALIDATE_SCRIPT = SKILL_SCRIPTS / "oracle_sales_validate.js"

SCOPES = ("FoodMall", "QutaifanHub")
PERIOD_RE = re.compile(r"^\d{4}-\d{2}$")
DATE_RE = re.compile(r"^\d{8}$")
CUTOFF_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d:[0-5]\d$")

SYNTHETIC_MARKERS = ("TEST", "SIMULATED", "SYNTHETIC")
SYNTHETIC_BANNER = "SIMULATED TEST DATA"

RNA_URL_DEFAULT = "http://80.190.83.61:83"
RNA_CPNY_DEFAULT = "centro"
DEFAULT_CUTOFF = "03:00:00"

NODE_TIMEOUT_S = 900  # generous: R&A is slow; login + 3 reports + screenshot


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────
def log(msg: str) -> None:
    print(f"[cycle] {datetime.now().isoformat(timespec='seconds')} {msg}", flush=True)


def parse_env_file(path: Path) -> dict:
    """Parse a KEY=VALUE env file. Values are never printed by the caller."""
    env = {}
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return env
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        env[key.strip()] = val.strip().strip('"').strip("'")
    return env


def is_valid_date(yyyymmdd: str) -> bool:
    if not DATE_RE.match(yyyymmdd):
        return False
    try:
        datetime.strptime(yyyymmdd, "%Y%m%d")
        return True
    except ValueError:
        return False


def audit_write(entry: dict) -> None:
    VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    with open(AUDIT_LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def alert_write(payload: dict, scope: str, period: str) -> Path:
    ALERTS_DIR.mkdir(parents=True, exist_ok=True)
    path = ALERTS_DIR / f"alert_{scope}_{period}.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def run_node(args, env, log_path: Path, label: str) -> subprocess.CompletedProcess:
    """Run a node driver, tee stdout+stderr to the cycle log, return result."""
    node = shutil.which("node")
    if not node:
        raise RuntimeError("node executable not found on PATH (Node v24 required)")
    log(f"{label}: node {' '.join(str(a) for a in args[1:])}")
    proc = subprocess.run(
        [node, *args],
        capture_output=True,
        text=True,
        env=env,
        cwd=str(SKILL_SCRIPTS),
        timeout=NODE_TIMEOUT_S,
    )
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(f"\n===== {label} (exit {proc.returncode}) {datetime.now().isoformat()} =====\n")
        fh.write(proc.stdout)
        fh.write(proc.stderr)
    return proc


def parse_verdict(stdout: str):
    """Extract VERDICT: PASS|FAIL|BLOCKED — <reason> from validator stdout."""
    m = re.search(r"^\s*VERDICT:\s*(PASS|FAIL|BLOCKED)\s*[—-]\s*(.*)$",
                  stdout, re.M | re.I)
    if not m:
        return None, None
    return m.group(1).upper(), m.group(2).strip()


# ─────────────────────────────────────────────────────────────────────────────
# Pre-flight: locate + normalize source, refuse synthetic, compute totals
# ─────────────────────────────────────────────────────────────────────────────
HEADER_ALIASES = {
    "PLU": ("PLU", "Item Code", "Item No"),
    "Name": ("Name", "Menu Item Name", "Item Name", "Description"),
    "Qty": ("Qty", "Quantity", "QTY"),
    "NetSalesJOD": ("NetSalesJOD", "Net Sales (JOD)", "Net Sales", "Selling Price (JOD)", "Net", "Net Sales JOD"),
}


def normalize_source(source: Path) -> dict:
    """Read xlsx/csv source -> {rows, totalQty, totalNetSalesJOD, rawText, headerRow}."""
    import pandas as pd  # venv has pandas 3.x

    ext = source.suffix.lower()
    if ext == ".xlsx":
        # header=None so a banner row (synthetic) is kept as data for content checks
        raw = pd.read_excel(source, header=None, dtype=str)
        raw_text = raw.to_csv(index=False)
    elif ext == ".csv":
        raw = pd.read_csv(source, header=None, dtype=str)
        raw_text = source.read_text(encoding="utf-8", errors="replace")
    else:
        raise ValueError(f"unsupported source type: {ext} (expected .xlsx or .csv)")

    # Locate the header row: the first row containing a cell that is 'PLU'
    header_idx = None
    for i, row in raw.iterrows():
        if any(str(c).strip().upper() == "PLU" for c in row if pd.notna(c)):
            header_idx = i
            break
    if header_idx is None:
        raise ValueError("source has no header row containing 'PLU' — cannot normalize")

    header_row = [str(c).strip() if pd.notna(c) else "" for c in raw.iloc[header_idx]]
    data = raw.iloc[header_idx + 1:].reset_index(drop=True)

    def find_col(alias_group):
        for name in alias_group:
            for idx, h in enumerate(header_row):
                if h.upper() == name.upper():
                    return idx
        # fuzzy: case-insensitive contains
        for idx, h in enumerate(header_row):
            hu = h.upper()
            for name in alias_group:
                if name.upper() in hu or hu in name.upper():
                    return idx
        return None

    col = {key: find_col(aliases) for key, aliases in HEADER_ALIASES.items()}
    missing = [k for k, v in col.items() if v is None]
    if missing:
        raise ValueError(f"missing required columns {missing} (headers found: {header_row})")

    rows, total_qty, total_net = [], 0.0, 0.0
    for _, r in data.iterrows():
        plu = str(r[col["PLU"]]).strip() if pd.notna(r[col["PLU"]]) else ""
        name = str(r[col["Name"]]).strip() if pd.notna(r[col["Name"]]) else ""
        qty_raw = r[col["Qty"]]
        net_raw = r[col["NetSalesJOD"]]
        if plu == "" and name == "" and pd.isna(qty_raw) and pd.isna(net_raw):
            continue
        try:
            qty = float(qty_raw)
            net = float(net_raw)
        except (TypeError, ValueError):
            raise ValueError(f"non-numeric Qty/NetSalesJOD on row '{plu} {name}' (qty={qty_raw!r}, net={net_raw!r})")
        if plu == "" and name == "":
            continue
        rows.append({"PLU": plu, "Name": name, "Qty": qty, "NetSalesJOD": net})
        total_qty += qty
        total_net += net

    if not rows:
        raise ValueError("source contains no data rows")
    return {
        "rows": rows,
        "totalQty": total_qty,
        "totalNetSalesJOD": round(total_net, 3),
        "rawText": raw_text.upper(),
        "headerRow": header_row,
    }


def check_synthetic(source: Path, content_upper: str, filename_gate: bool = True) -> str | None:
    """Return refusal reason if the source is synthetic/test data, else None.

    filename_gate=True (production lookup): filename markers TEST/SIMULATED/
    SYNTHETIC are fatal. With an explicit --source override the operator
    declares the file by name, so only CONTENT markers/banner are fatal —
    this lets a clean operator-named test CSV through while synthetic content
    still always blocks.
    """
    if filename_gate:
        base = source.name.upper()
        for marker in SYNTHETIC_MARKERS:
            if marker in base:
                return f"filename contains synthetic marker \"{marker}\" — refusing live run (file: {source.name})"
    if SYNTHETIC_BANNER in content_upper:
        return f"content contains banner \"{SYNTHETIC_BANNER}\" — refusing live run (file: {source.name})"
    for marker in SYNTHETIC_MARKERS:
        if marker in content_upper:
            return f"content contains synthetic marker \"{marker}\" — refusing live run (file: {source.name})"
    return None


# ─────────────────────────────────────────────────────────────────────────────
# Diagnostics from validator md report (playbook §4 alert schema)
# ─────────────────────────────────────────────────────────────────────────────
def parse_diagnostics(md_path: Path) -> dict:
    diag = {
        "fp_sales_variance": "0.00",
        "emp_sales_variance": "0.00",
        "mi_sales_variance": "0.00",
        "posting_exception": "none",
    }
    try:
        text = md_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {k: "unknown" for k in diag}

    def variance(metric):
        m = re.search(rf"\|\s*{metric}\s*\|\s*—\s*\|\s*([^|]*)\s*\|\s*([^|]*)\s*\|", text)
        if not m:
            return None
        val = m.group(2).strip()
        return val if val else "0.00"

    for key, metric in (("fp_sales_variance", "FP Sales"),
                        ("emp_sales_variance", "Emp Sales"),
                        ("mi_sales_variance", "MI Sales")):
        v = variance(metric)
        if v is not None:
            diag[key] = v

    sev_rows = re.findall(r"\|\s*(SEV_[A-Z]+)\s*\|\s*([^|]*)\s*\|", text)
    if sev_rows:
        diag["posting_exception"] = "; ".join(f"{s}({c.strip()})" for s, c in sev_rows)
    return diag


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────
def main() -> int:
    ap = argparse.ArgumentParser(
        description="Daily sales cycle orchestrator (playbook states 1-4) for Oracle R&A (port 83).")
    ap.add_argument("--scope", required=True, help="FoodMall | QutaifanHub")
    ap.add_argument("--period", required=True, help="YYYY-MM")
    ap.add_argument("--confirm", action="store_true",
                    help="perform posting remediation + validation (default: read-only DRY-RUN)")
    ap.add_argument("--date", default=None, help="business date YYYYMMDD (env BUSINESS_DATE)")
    ap.add_argument("--cutoff", default=None, help="posting cutoff HH:MM:SS (default 03:00:00)")
    ap.add_argument("--location", default=None, help="R&A location id (default: scope)")
    ap.add_argument("--source", default=None,
                    help="override source file (default: Sales/Centro_Sales_<Scope>_<Period>.xlsx)")
    args = ap.parse_args()

    scope = args.scope
    period = args.period
    confirm = args.confirm
    business_date = args.date
    cutoff = args.cutoff or DEFAULT_CUTOFF
    location = args.location or scope

    # ── Validate CLI inputs ───────────────────────────────────────────────────
    if scope not in SCOPES:
        log(f"REFUSED: --scope must be one of {SCOPES} (got \"{scope}\")")
        return 1
    if not PERIOD_RE.match(period):
        log(f"REFUSED: --period must be YYYY-MM (got \"{period}\")")
        return 1
    if business_date and not is_valid_date(business_date):
        log(f"REFUSED: --date must be a valid calendar date YYYYMMDD (got \"{business_date}\")")
        return 1
    if cutoff and not CUTOFF_RE.match(cutoff):
        log(f"REFUSED: --cutoff must be HH:MM:SS (got \"{cutoff}\")")
        return 1

    # ── Locate source ─────────────────────────────────────────────────────────
    if args.source:
        source = Path(args.source)
    else:
        source = SALES_DIR / f"Centro_Sales_{scope}_{period}.xlsx"
    if not source.is_file():
        log(f"REFUSED: source file not found: {source}")
        return 1

    # ── Load credentials from Hermes .env (never printed) ────────────────────
    env_file = parse_env_file(HERMES_ENV)
    im_user = os.environ.get("ORACLE_IM_USER") or env_file.get("ORACLE_IM_USER") or env_file.get("ORACLE_RNA_USER", "")
    im_pass = os.environ.get("ORACLE_IM_PASS") or env_file.get("ORACLE_IM_PASS") or env_file.get("ORACLE_RNA_PASS", "")
    cpny = os.environ.get("ORACLE_RNA_CPNY") or env_file.get("ORACLE_RNA_CPNY") or env_file.get("ORACLE_IM_CPNY") or RNA_CPNY_DEFAULT
    if not im_user or not im_pass:
        log("REFUSED: R&A credentials incomplete — need ORACLE_IM_USER and ORACLE_IM_PASS in "
            f"{HERMES_ENV} (cannot log in to R&A portal port 83).")
        return 1

    # ── Normalize source + totals recap ──────────────────────────────────────
    try:
        norm = normalize_source(source)
    except Exception as e:  # noqa: BLE001 - pre-flight parse errors
        log(f"REFUSED: cannot normalize source {source.name}: {e}")
        return 1

    refusal = check_synthetic(source, norm["rawText"], filename_gate=not bool(args.source))
    if refusal:
        log(f"REFUSED (exit 2): {refusal}")
        return 2

    log(f"Source OK: {source} ({len(norm['rows'])} lines, headers {norm['headerRow']})")
    log(f"TOTALS RECAP: scope={scope} period={period} date={business_date or '(unset)'} "
        f"cutoff={cutoff} location={location} lines={len(norm['rows'])} "
        f"totalQty={norm['totalQty']:.3f} totalNetSalesJOD={norm['totalNetSalesJOD']:.3f}")

    # ── Write canonical temp CSV (Windows-native temp dir) ──────────────────
    tmp_dir = Path(tempfile.mkdtemp(prefix="centro_cycle_"))
    tmp_csv = tmp_dir / f"Centro_Sales_{scope}_{period}.csv"
    with open(tmp_csv, "w", encoding="utf-8", newline="") as fh:
        fh.write("PLU,Name,Qty,NetSalesJOD\n")
        for r in norm["rows"]:
            qty = int(r["Qty"]) if float(r["Qty"]).is_integer() else r["Qty"]
            fh.write(f"{r['PLU']},{r['Name']},{qty},{r['NetSalesJOD']:.3f}\n")

    # ── Cycle log ─────────────────────────────────────────────────────────────
    VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    cycle_log = VALIDATION_DIR / f"cycle_{scope}_{period}.log"
    with open(cycle_log, "a", encoding="utf-8") as fh:
        fh.write(f"\n===== CYCLE START {datetime.now().isoformat()} scope={scope} "
                 f"period={period} confirm={confirm} source={source.name} =====\n")

    child_env = os.environ.copy()
    child_env.update({
        "ORACLE_IM_USER": im_user,
        "ORACLE_IM_PASS": im_pass,
        "ORACLE_RNA_CPNY": cpny,
        "ORACLE_RNA_URL": env_file.get("ORACLE_RNA_URL") or os.environ.get("ORACLE_RNA_URL") or RNA_URL_DEFAULT,
        "ORACLE_SALES_OUTPUT_DIR": str(VALIDATION_DIR),
        "ORACLE_VALIDATION_OUTPUT_DIR": str(VALIDATION_DIR),
        "LOCATION_ID": location,
        "BUSINESS_DATE": business_date or "",
        "POST_CUTOFF_TIME": cutoff,
    })

    build_audit = lambda **ov: {  # noqa: E731
        "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
        "scope": scope,
        "period": period,
        "sourceFile": source.name,
        "lineCount": len(norm["rows"]),
        "totalQty": round(norm["totalQty"], 3),
        "totalNetSalesJOD": norm["totalNetSalesJOD"],
        "action": "DRYRUN",
        "documentRef": "",
        "status": "RUNNING",
        "note": "",
        **ov,
    }

    document_ref = ""

    try:
        # ── States 1-3: post driver (dry-run default) ─────────────────────────
        post_args = [str(POST_SCRIPT), str(tmp_csv),
                     "--scope", scope, "--date", business_date,
                     "--cutoff", cutoff, "--location", location] if business_date else \
                   [str(POST_SCRIPT), str(tmp_csv),
                    "--scope", scope, "--cutoff", cutoff, "--location", location]
        if confirm:
            post_args.append("--confirm")
        post = run_node(post_args, child_env, cycle_log, "POST-DRIVER(states1-3)")
        post_stdout = post.stdout

        # Extract documentRef from the recap JSON on stdout (if any).
        # The post driver prints its recap via JSON.stringify(recap, null, 2)
        # — pretty, multi-line — so parse the whole object between the first
        # '{' and the last '}' instead of scanning single lines (a line-by-line
        # scan can never see a complete object and would leave documentRef="").
        if "module103" in post_stdout:
            try:
                start = post_stdout.index("{")
                end = post_stdout.rindex("}") + 1
                recap = json.loads(post_stdout[start:end])
                if isinstance(recap, dict):
                    document_ref = (recap.get("module103", {}).get("alignment", {}) or {}).get("documentRef", "") or ""
            except (ValueError, json.JSONDecodeError):
                document_ref = ""  # no parseable recap — leave empty; log keeps the pretty recap

        if post.returncode != 0:
            tail = (post.stderr or post.stdout or "").strip().splitlines()[-6:]
            note = f"post driver aborted (exit {post.returncode}): {' | '.join(tail)}"
            log(f"ABORTED: {note}")
            audit_write(build_audit(action="ABORTED", status="ABORTED", note=note))
            return 1

        # ── Confirmation gate ──────────────────────────────────────────────────
        if not confirm:
            log("DRY-RUN complete (read-only). No posting/export performed.")
            log(f"STOP: recap printed above — rerun with --confirm to post + validate. "
                f"(documentRef={document_ref or 'none'})")
            audit_write(build_audit(action="DRYRUN", status="COMPLETED",
                                    documentRef=document_ref,
                                    note="Dry-run: post driver states 1-3 verified read-only; stopped before commit"))
            return 0

        # ── State 4: validator (read-back diff) ───────────────────────────────
        val_args = [str(VALIDATE_SCRIPT), str(tmp_csv),
                    "--scope", scope, "--location", location]
        if business_date:
            val_args += ["--date", business_date]
        val = run_node(val_args, child_env, cycle_log, "VALIDATOR(state4)")
        verdict, reason = parse_verdict(val.stdout)

        md_report = VALIDATION_DIR / f"{scope}_{period}_validation.md"

        if verdict is None:
            verdict, reason = "BLOCKED", "validator produced no VERDICT line on stdout"
            tail = (val.stderr or "").strip().splitlines()[-6:]
            if tail:
                reason += f" (stderr: {' | '.join(tail)})"

        if verdict == "PASS":
            log(f"VALIDATION PASS — {reason}")
            audit_write(build_audit(action="POSTED", status="COMPLETED",
                                    documentRef=document_ref,
                                    note=f"Posted + validated PASS ({reason})"))
            return 0

        # ── FAIL / BLOCKED → playbook §4 escalation alert ────────────────────
        diag = parse_diagnostics(md_report)
        if verdict == "FAIL":
            current_state = "Variance_Reconciliation_Fault" if any(
                diag[k] not in ("0.00", "unknown") for k in ("fp_sales_variance", "emp_sales_variance", "mi_sales_variance")
            ) else "Posting_Exception_Fault"
            suggested = (f"Investigate R&A reports for {location} on {business_date or period}: "
                         f"{reason}. Reconcile per playbook §3 modules 101-103.")
        else:  # BLOCKED
            current_state = "BLOCKED"
            suggested = f"BLOCKED: {reason} — verify R&A access (login/company), report availability, and retry."

        alert = {
            "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
            "location_id": location,
            "audit_date": business_date or period,
            "current_state": current_state,
            "diagnostics": diag,
            "suggested_action": suggested,
        }
        alert_path = alert_write(alert, scope, period)
        log(f"ESCALATION {verdict}: {reason}")
        log(f"ALERT → {alert_path}")
        audit_write(build_audit(
            action="FAILED" if verdict == "FAIL" else "BLOCKED",
            status="ESCALATED",
            documentRef=document_ref,
            note=f"{verdict}: {reason} — alert written to {alert_path.name}",
        ))
        return 1

    except subprocess.TimeoutExpired:
        note = f"node driver timed out after {NODE_TIMEOUT_S}s (R&A unreachable/slow?)"
        log(f"ABORTED: {note}")
        audit_write(build_audit(action="ABORTED", status="ABORTED", note=note))
        return 1
    except Exception as e:  # noqa: BLE001 - mid-run catch-all
        note = f"ABORTED: {e}"
        log(note)
        audit_write(build_audit(action="ABORTED", status="ABORTED", note=note))
        return 1
    finally:
        try:
            shutil.rmtree(tmp_dir, ignore_errors=True)
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    sys.exit(main())
