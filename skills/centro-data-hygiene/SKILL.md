---
name: centro-data-hygiene
description: Clean, standardize, and audit Centro spreadsheet data.
version: 0.1.0
author: Ahmad Qutifan, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [centro, data-cleaning, oracle-import, spreadsheet, hygiene]
    related_skills: [centro-recipe-costing, centro-cogs-variance, oracle-im-import-format]
---

# Centro data hygiene

Centro's data has accumulated across Oracle migrations, chef submissions, scanned documents, and Excel exports. This skill applies Centro's naming conventions, unit standards, Arabic/English handling, and duplicate detection to produce import-ready files.

## When to Use

- Clean ingredient lists, item masters, recipe registers, raw material files, or sales exports
- Standardize names to Title Case, singular, general-word-first convention
- Convert units to base units (kg, g, L, ml, each, piece)
- Detect and report duplicate types: exact, near-duplicates, competing masters
- Audit files for blank fields, duplicate numbers, name length, zero quantities, zero costs, orphan refs, mixed scripts, text-formatted numbers, whitespace, inconsistent units, merged cells, stray rows

**Don't use for:**
- Operational decisions (loss %, yields, portion sizes) — flag for chef review only
- Fabricating missing values — blanks stay blank and get flagged
- Silent modifications — every change requires a change log

## Prerequisites

- Python 3.10+ with `openpyxl`, `pandas`, `xlrd` (for legacy .xls)
- Access to Centro workspace: `C:\Users\Ahmad\OneDrive - Qutaifan\`
- Source files in `01_Reference/` (never modify originals)
- Write output to dated copies in `03_Analysis/`

## How to Run

```bash
# Example: clean Centro_Item_Master.xlsx
python scripts/centro_clean_item_master.py \
  --input "01_Reference/Centro_Item_Master.xlsx" \
  --output "03_Analysis/Centro_Item_Master_2026-08-17_clean.xlsx" \
  --audit "03_Analysis/Centro_Item_Master_2026-08-17_audit.xlsx"
```

## Quick Reference

| Task | Command Pattern |
|------|-----------------|
| Clean item master | `centro_clean_item_master.py --input <src> --output <dst> --audit <audit>` |
| Clean recipe master | `centro_clean_recipe_master.py --input <src> --output <dst> --audit <audit>` |
| Audit any Centro file | `centro_audit_file.py --input <src> --output <audit>` |
| Standardize units | `centro_standardize_units.py --input <src> --output <dst>` |
| Detect near-duplicates | `centro_find_near_duplicates.py --input <src> --output <pairs>` |

## Procedure

1. **Copy source** to dated working file: `cp 01_Reference/Source.xlsx 03_Analysis/Source_YYYY-MM-DD.xlsx`
2. **Load workbook** with `openpyxl` preserving formatting for audit
3. **Run audit checks** (all 12 checks from skill body) → produce audit table
4. **Present near-duplicate pairs** side-by-side for human confirmation — never auto-merge
5. **Apply cleaning rules** to working copy only:
   - Trim whitespace, collapse double spaces
   - Title Case names, singular, general-word-first
   - Separate Arabic names to `Name (AR)` column
   - Standardize units to lowercase base units (kg, g, L, ml, each, piece)
   - Remove exact duplicates (keep most recent)
   - Flag competing masters — report overlap, don't pick winner
6. **Write cleaned file** with flat table: single header row 1, no merged cells, no spacer rows, no totals in data block
7. **Write audit report** with blocking vs advisory separation
8. **Log every change**: original value, new value, reason

**Completion criterion:** Audit report produced with 0 blocking issues; cleaned file passes Oracle import pre-flight.

## Pitfalls

- **Mixed-script cells** break sorting/matching — always separate Arabic to dedicated column
- **Numbers stored as text** (leading apostrophe) cause silent import failures — audit check #8 catches this
- **Merged cells** break Power Query, Copilot, Oracle import — audit check #11 catches this
- **Near-duplicates** may be different grades/brands/pack sizes — never auto-merge
- **Competing masters** are governance issues — report, don't decide

## Verification

- Run `oracle-im-import-format` pre-flight checklist on cleaned file → 0 blocking errors
- Audit report shows all 12 checks completed with blocking/advisory separation
- Change log exists with original/new/reason for every modification
- Source file in `01_Reference/` unchanged (verify hash)
- Cleaned file has flat structure: 1 header row, no merged cells, no blank spacer rows