# Centro Oracle SOP Playbook

This playbook translates Oracle Hospitality guidance into day-to-day operating procedures for Centro Restaurants.

## 1. Operating model

### Source authority
- Use [Centro_Data_Index.md](../Centro_Data_Index.md) before any analysis.
- Never work from archive files.
- Treat master records in `01_Reference/` as the authoritative baseline.
- Treat `02_Operations/` as the operational source for the dated period.
- Treat `03_Analysis/` as derived reporting, not the root source.

### Working discipline
- Work on a copy of each source file.
- Preserve raw data and record changes.
- Keep assumptions explicit.
- Keep formulas and logic traceable.
- Flag operational facts instead of silently adjusting them.

## 2. Daily workflow

### Step 1: Identify the source
- Confirm the file purpose and time period.
- Find the canonical file and note the relevant sheet or table.
- Verify the naming pattern before using data.

### Step 2: Audit the data
Check:
- duplicate records
- blank keys and required fields
- invalid units
- missing conversions
- price variance exceptions
- orphan references
- mixed-script names
- merged cells or stray notes

### Step 3: Standardize and validate
- Normalize units to approved base values.
- Ensure conversion factors exist.
- Keep Arabic names separate.
- Keep Title Case and consistent naming.
- Correct formatting without changing business meaning.

### Step 4: Reconcile with Oracle rules
- Validate hierarchy and references.
- Validate cost center settings.
- Validate menu link propagation logic.
- Check recipe depletion logic and modifier treatment.
- Review any variance before final approval.

### Step 5: Prepare for approval
- Document assumptions.
- Separate explained and unexplained variance.
- Package a clear summary for review.
- Do not submit a file with unresolved blocking issues.

## 3. Inventory control procedures

### Cost centers
- Configure standard stores and warehouses accurately.
- Use transit logic for receiving flows that require two-step acceptance.
- Maintain master cost center relationships for menu item link propagation.

### Inventory counts
- Preserve date locking settings.
- Do not populate dates by default.
- Validate the selected count cycle and financial period.

### Stock movement
- Record inbound and outbound movement in the correct logical flow.
- Confirm receiving and transfer status before reporting usage.
- Trace all depletion to recipe or menu link logic.

## 4. Recipe and menu linkage procedures

- Keep menu item links attached to the correct cost center.
- Preserve portfolio-level menu levels for portion variants.
- Do not discard negative modifier links.
- Review recipe quantities before import.
- Treat recipe yields and losses as operational facts requiring review, not silent editing.

## 5. COGS and variance review

### Review sequence
1. Calculate theoretical usage from menu links and recipes.
2. Compare to physical stock movement.
3. Separate explained and unexplained variance.
4. Confirm whether the variance is a real issue or a data mapping issue.
5. Escalate only after the traceable root cause is understood.

### Red flags
- sudden variation without corresponding sales change
- missing or broken recipe links
- negative modifiers being removed
- unit conversion gaps
- count dates outside the valid period

## 6. Governance and escalation

Escalate to the process owner when:
- a file is materially incomplete
- a variance cannot be explained by a valid operational reason
- a control setting appears inconsistent with Oracle policy
- a master file may need a formal update rather than a local correction

Approval is only valid when the file passes the validation checklist and the variance review notes are complete.
