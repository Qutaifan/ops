---
name: centro-data-fix
description: Use when correcting, cleaning, or standardizing Centro spreadsheet data with complete audit traceability. Enforces Title Case, Arabic isolation, duplicate handling, and non-destructive editing.
---

# Centro Data Hygiene & Controlled Correction

Operational data feeds cost calculations and Oracle staging. All corrections must follow strict data hygiene.

## 1. Naming & Text Normalization
- **Title Case & Singular**: English names must use Title Case with the most general word first (`Chicken Breast Boneless`).
- **No Canonical Abbreviations**: Never abbreviate in canonical names (`Extra Virgin Olive Oil`, not `EVOO`).
- **Arabic Isolation**: Arabic text must reside in a dedicated `Name (AR)` column. Never mix Arabic and English scripts in the same cell.

## 2. Duplicate Resolution Protocol
- **Exact Duplicates** (identical number and name): Safe to deduplicate, retaining the most recent record.
- **Near-Duplicates** (e.g. `Tomato Paste` vs `Tomato  Paste`): **Do not auto-merge.** Present candidate pairs side-by-side for operator confirmation to avoid merging different pack sizes or grades.
- **Competing Masters**: Flag overlapping files for governance triage; never unilaterally overwrite.

## 3. Working Safeguards
- Always operate on dated working copies (`Centro_<Subject>_<Scope>_<YYYY-MM>.xlsx`).
- Maintain an audit change log: `Row`, `Column`, `Original Value`, `New Value`, `Reason`.
- Do not fabricate missing values or guess unit costs; flag gaps.
- Chef-provided operational metrics (yield %, loss %) must be preserved.
