---
name: centro-recipe-ops
description: Use when working with Centro recipes, ingredient mixes, recipe master files, portion variants, or recipe linkage. Applies recipe integrity, menu-level logic, and operational review rules.
---

# Centro recipe operations

Recipe logic is the control layer for all downstream stock and sales work.

- Check each recipe against the item master and the recipe master.
- Preserve valid negative modifiers and menu-level portion links.
- Treat large and small variants as separate menu-level expressions of the same recipe family.
- Review yields, losses, and portion sizes as chef-provided facts, not assumptions.
- Do not discard a valid ingredient or portion link because it appears unusual.

Recipe updates must be traceable to the source file and a review decision.
