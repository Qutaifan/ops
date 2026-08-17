import openpyxl
import os

def audit_details():
    # 1. Check Recipe Master
    wb_rec = openpyxl.load_workbook('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_Recipe_Master.xlsx', data_only=True)
    ws_rec = wb_rec['Recipes']
    missing_numbers = []
    naming_issues = []
    for r in range(2, ws_rec.max_row + 1):
        name = ws_rec.cell(row=r, column=2).value
        num = ws_rec.cell(row=r, column=3).value
        group = ws_rec.cell(row=r, column=4).value
        if not num:
            missing_numbers.append((r, name, group))
        if name:
            if name.startswith(' ') or name.endswith(' ') or '.x' in name or name.isupper():
                naming_issues.append((r, name))

    print(f"Recipe Master: {ws_rec.max_row - 1} recipes.")
    print(f"  Missing recipe numbers: {len(missing_numbers)}")
    for m in missing_numbers[:10]:
        print(f"    Row {m[0]}: Name='{m[1]}', Group='{m[2]}'")
    print(f"  Naming hygiene issues: {len(naming_issues)}")
    for n in naming_issues[:10]:
        print(f"    Row {n[0]}: '{n[1]}'")

    # 2. Check MenuItem Links
    wb_links = openpyxl.load_workbook('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_MenuItem_Links.xlsx', data_only=True)
    ws_links = wb_links['MenuItemLinking']
    unlinked = 0
    linked = 0
    neg_mods = 0
    for r in range(2, ws_links.max_row + 1):
        plu = ws_links.cell(row=r, column=2).value
        name = ws_links.cell(row=r, column=4).value
        rec_item = ws_links.cell(row=r, column=7).value
        qty = ws_links.cell(row=r, column=9).value
        if rec_item is None:
            unlinked += 1
        else:
            linked += 1
        if qty and float(qty) < 0:
            neg_mods += 1

    print(f"\nMenuItem Links: {ws_links.max_row - 1} rows.")
    print(f"  Linked: {linked}, Unlinked: {unlinked}, Negative Modifiers: {neg_mods}")

    # 3. Check for recipe ingredient files in Desktop or other folders
    print("\nSearching for recipe ingredient files across workspace...")
    for root, dirs, files in os.walk('C:/Users/Ahmad/OneDrive - Qutaifan'):
        if '_Archive' in root or '.git' in root or '.venv' in root:
            continue
        for f in files:
            if 'recipe' in f.lower() or 'ingredient' in f.lower() or 'cost' in f.lower() or 'menu' in f.lower():
                print(f"  Found: {os.path.join(root, f)}")

audit_details()
