import openpyxl

wb_item = openpyxl.load_workbook('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_Item_Master.xlsx', data_only=True)
ws_items = wb_item['Items']
ws_ig = wb_item['ItemGroups']
ws_mg = wb_item['MajorGroups']
ws_og = wb_item['OverGroups']

print("=== ITEM MASTER AUDIT ===")
item_rows = []
duplicate_numbers = []
seen_nums = {}
long_names = []
non_title_names = []
missing_costs = []

for r in range(2, ws_items.max_row + 1):
    num = ws_items.cell(row=r, column=1).value
    name = ws_items.cell(row=r, column=2).value
    ig = ws_items.cell(row=r, column=3).value
    unit = ws_items.cell(row=r, column=4).value
    interval = ws_items.cell(row=r, column=5).value
    active = ws_items.cell(row=r, column=6).value
    
    if num in seen_nums:
        duplicate_numbers.append((r, num, name, seen_nums[num]))
    else:
        seen_nums[num] = (r, name)
        
    if name and len(str(name)) > 60:
        long_names.append((r, name, len(str(name))))
        
    if name and (name.startswith(' ') or name.endswith(' ') or name != name.title()):
        non_title_names.append((r, name))

print(f"Total Items: {ws_items.max_row - 1}")
print(f"Duplicate item numbers: {len(duplicate_numbers)}")
for d in duplicate_numbers:
    print(f"  Row {d[0]}: Num={d[1]}, Name='{d[2]}' (Clashes with Row {d[3][0]}: '{d[3][1]}')")

print(f"Names > 60 chars: {len(long_names)}")
for l in long_names[:5]:
    print(f"  Row {l[0]}: Length={l[2]}, Name='{l[1]}'")

print(f"Non-TitleCase / Spacing anomalies: {len(non_title_names)}")
for nt in non_title_names[:10]:
    print(f"  Row {nt[0]}: '{nt[1]}'")

# Groups
print(f"\nItem Groups: {ws_ig.max_row - 1}")
print(f"Major Groups: {ws_mg.max_row - 1}")
print(f"Over Groups: {ws_og.max_row - 1}")

# Recipe Master Audit
wb_rec = openpyxl.load_workbook('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_Recipe_Master.xlsx', data_only=True)
ws_rec = wb_rec['Recipes']
missing_rec_nums = []
rec_groups = set()
for r in range(2, ws_rec.max_row + 1):
    name = ws_rec.cell(row=r, column=2).value
    num = ws_rec.cell(row=r, column=3).value
    grp = ws_rec.cell(row=r, column=4).value
    rec_groups.add(grp)
    if not num:
        missing_rec_nums.append((r, name, grp))

print("\n=== RECIPE MASTER AUDIT ===")
print(f"Total Recipes: {ws_rec.max_row - 1}")
print(f"Missing Recipe Numbers: {len(missing_rec_nums)}")
for mr in missing_rec_nums[:10]:
    print(f"  Row {mr[0]}: '{mr[1]}' (Group: {mr[2]})")
print(f"Recipe Groups ({len(rec_groups)}): {rec_groups}")

# MenuItem Links Audit
wb_links = openpyxl.load_workbook('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_MenuItem_Links.xlsx', data_only=True)
ws_links = wb_links['MenuItemLinking']
unlinked_links = []
linked_count = 0
for r in range(2, ws_links.max_row + 1):
    plu = ws_links.cell(row=r, column=2).value
    name = ws_links.cell(row=r, column=4).value
    rec = ws_links.cell(row=r, column=7).value
    if not rec:
        unlinked_links.append((r, plu, name))
    else:
        linked_count += 1

print("\n=== MENU ITEM LINKS AUDIT ===")
print(f"Total Links Rows: {ws_links.max_row - 1}")
print(f"Linked: {linked_count}, Unlinked (Empty Recipe): {len(unlinked_links)}")
print("Sample Unlinked Items:")
for ul in unlinked_links[:10]:
    print(f"  Row {ul[0]}: PLU {ul[1]} - '{ul[2]}'")
