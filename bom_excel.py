"""Readable Excel export of the recorded engineering BOM hierarchy."""
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


def add_level_sheet(workbook, table):
    sheet = workbook.create_sheet('BOM levels', 0)
    sheet.append(['DRAFT: source hierarchy only; not an approved order BOM. Review source, options, quantities and applicability.'])
    sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=7)
    sheet['A1'].font = Font(bold=True, color='9C0006')
    columns = ['Level', 'Item code', 'Description', 'Parent item', 'Source quantity', 'Source BOM', 'Parent check', 'Path', 'Source parent', 'Sequence', 'Valid from', 'Valid to', 'Production BOM flag']
    sheet.append(columns)
    for cell in sheet[2]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='284A98')
    for record in table.fillna('').to_dict('records'):
        values = [record.get(column, '') for column in columns]
        values = ["'" + v if isinstance(v, str) and v.startswith(('=', '+', '-', '@')) else v for v in values]
        sheet.append(values)
        row = sheet.max_row
        level = int(record.get('Level', 0))
        sheet.cell(row, 2).alignment = Alignment(indent=min(level, 15))
        if level == 0:
            for cell in sheet[row]:
                cell.font = Font(bold=True)
                cell.fill = PatternFill('solid', fgColor='DCE8F2')
    for column, width in {'A': 9, 'B': 28, 'C': 48, 'D': 22, 'E': 18, 'F': 22, 'G': 22, 'H': 55, 'I': 22, 'J': 15, 'K': 18, 'L': 18, 'M': 22}.items():
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = 'D3'
    sheet.auto_filter.ref = f'A2:M{sheet.max_row}'
    return sheet


def level_workbook(table):
    workbook = Workbook()
    workbook.remove(workbook.active)
    add_level_sheet(workbook, table)
    output = BytesIO()
    workbook.save(output)
    return output.getvalue()
