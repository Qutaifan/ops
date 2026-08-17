import openpyxl
import os

def inspect_file(filepath):
    print("=" * 80)
    print(f"INSPECTING: {os.path.basename(filepath)}")
    print("=" * 80)
    if not os.path.exists(filepath):
        print("FILE NOT FOUND!")
        return

    wb = openpyxl.load_workbook(filepath, data_only=True)
    print(f"Sheet names: {wb.sheetnames}")
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        print(f"\n--- Sheet: {sheet_name} (Max rows: {ws.max_row}, Max cols: {ws.max_column}) ---")
        headers = [cell.value for cell in ws[1] if cell.value is not None]
        print(f"Headers: {headers}")
        
        # Sample first 5 rows
        print("Sample data (first 5 rows):")
        for r in range(2, min(7, ws.max_row + 1)):
            row_vals = [ws.cell(row=r, column=c).value for c in range(1, len(headers) + 1)]
            print(f"  Row {r}: {row_vals}")

inspect_file('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_Item_Master.xlsx')
inspect_file('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_Recipe_Master.xlsx')
inspect_file('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_MenuItem_Links.xlsx')
