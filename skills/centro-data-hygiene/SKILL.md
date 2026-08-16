---
name: centro-data-hygiene
description: Use when cleaning, standardising, deduplicating, or auditing Centro Restaurants spreadsheet data — ingredient lists, item masters, recipe registers, raw material files, or sales exports. Applies Centro's naming conventions, unit standards, Arabic and English handling, and duplicate detection. Trigger on requests to clean data, remove duplicates, standardise names, fix a messy sheet, consolidate files, or audit a data file.
---

# Centro data hygiene

Centro's data has accumulated across Oracle migrations, chef submissions, scanned documents, and Excel exports. Cleaning it follows these conventions.

## Naming conventions

**Item and ingredient names**: Title Case, singular, most general word first.
- `Chicken Breast Boneless` not `boneless chicken breasts` or `BONELESS CHICKEN BREAST`
- This puts related items adjacent when sorted — all chicken cuts group together.

**Never abbreviate in the canonical name.** `Extra Virgin Olive Oil`, not `EVOO`. Abbreviations belong in a separate alias column if they're needed for matching.

**Recipe names**: Title Case, matching the menu name where one exists. Where a recipe exists in multiple portion sizes, the base recipe carries the plain name and variants are explicit: `Fries` and `Fries Large`, not `Fries` and `Fries 2`.

**Arabic content**: keep Arabic names in a dedicated `Name (AR)` column, never mixed into the English name column. Mixed-script cells break sorting, matching, and search. Where a file is Arabic-primary, still keep the two columns separate.

## Units

Standardise to base units: `kg`, `g`, `L`, `ml`, `each`, `piece`. Lowercase, no periods.

Recipe/production units (cup, tsp, oz, portion) are legitimate but must carry a conversion factor to a base unit. A recipe unit with no conversion is a data error, not a valid row.

Never mix units within a column. If a quantity column contains both grams and kilograms, split it or convert it — do not leave it ambiguous.

## Duplicate detection

Three kinds, handled differently:

**Exact duplicates** — identical name and number. Safe to remove, keeping the most recently modified.

**Near-duplicates** — same item, different spelling or spacing (`Tomato Paste` / `Tomatoe Paste` / `Tomato  Paste`). Do **not** auto-merge. Present them as a candidate-pairs table with both rows shown side by side and let a human confirm. Auto-merging near-duplicates silently destroys the distinction between genuinely different items — different grades, brands, or pack sizes often differ only by a word.

**Competing masters** — multiple files claiming to be authoritative (`Master_Recipes.xlsx`, `Recipes_Complete.xlsx`, `Recipes_Final_v3.xlsx`). This is a governance problem, not a data problem. Report which files overlap and where they disagree; do not pick a winner unilaterally.

## Audit checks

When auditing a Centro data file, check and report:

1. Blank required fields (name, number, unit)
2. Duplicate item/recipe numbers
3. Names over 60 characters (Oracle's limit)
4. Zero or negative quantities where they shouldn't be
5. Zero-cost items
6. Orphan references — ingredient item numbers with no matching item row
7. Mixed-script cells
8. Numbers stored as text (leading apostrophes, left-aligned numerics)
9. Trailing/leading whitespace and double spaces
10. Inconsistent units within a column
11. Merged cells (they break every downstream operation)
12. Rows below the data block containing stray notes or totals

Report as a table: Sheet, Row, Column, Issue, Current Value, Suggested Value. Separate **blocking** issues from **advisory** ones.

## Rules

**Never silently modify data.** Every change goes in a change log — original value, new value, reason. Centro data feeds cost calculations; an unlogged correction becomes an unexplainable number three months later.

**Preserve the original file.** Work on a copy, named with the date. Never overwrite a source file.

**Do not fabricate missing values.** A blank unit cost stays blank and gets flagged. Filling it with an average or a guess produces a cost sheet that looks complete and is wrong.

**Flag, don't fix, anything operational.** Loss percentages, portion sizes, and yields are chef-provided. Odd-looking values get flagged for review, never adjusted.

## Output structure

Cleaned files use one flat table per sheet: a single header row at row 1, no merged cells, no blank spacer rows, no totals row inside the data block. Totals go on a separate summary sheet. This is what makes the file usable by Copilot, by Power Query, and by an Oracle import — all three break on decorative formatting.
