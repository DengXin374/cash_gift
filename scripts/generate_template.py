"""Generate Excel import template for gift records."""
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

def generate_template():
    """Generate enhanced Excel template with examples and instructions."""
    # 创建工作簿
    wb = Workbook()
    sheet = wb.active
    sheet.title = '礼金记录'

    # 定义样式
    header_font_white = Font(bold=True, size=11, color='FFFFFF')
    header_fill = PatternFill(start_color='D8322C', end_color='D8322C', fill_type='solid')
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # 表头
    headers = ['姓名', '金额', '收/支', '事件类型', '日期', '备注']
    for col, header in enumerate(headers, start=1):
        cell = sheet.cell(row=1, column=col, value=header)
        cell.font = header_font_white
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin_border

    # 示例数据
    examples = [
        ['张三', 500, '支', '结婚', '2025-01-15', '同事婚礼'],
        ['李四', 800, '收', '结婚', '2025-02-20', '我的婚礼收到'],
        ['王五', 300, '支', '满月', '2025-03-10', '朋友孩子满月'],
        ['赵六', 200, '支', '生日', '2025-04-05', '长辈生日'],
        ['钱七', 1000, '收', '乔迁', '2025-05-01', '新房乔迁收到'],
    ]

    for row_idx, row_data in enumerate(examples, start=2):
        for col_idx, value in enumerate(row_data, start=1):
            cell = sheet.cell(row=row_idx, column=col_idx, value=value)
            cell.border = thin_border
            if col_idx == 2:  # 金额列右对齐
                cell.alignment = Alignment(horizontal='right')
            elif col_idx in [3, 5]:  # 收/支和日期居中
                cell.alignment = Alignment(horizontal='center')

    # 添加说明工作表
    help_sheet = wb.create_sheet(title='填写说明')
    help_data = [
        ['字段', '是否必填', '说明', '示例'],
        ['姓名', '必填', '礼金往来对象的姓名，2-64个字符', '张三'],
        ['金额', '必填', '礼金金额，必须大于0', '500'],
        ['收/支', '必填', '收入填"收"，支出填"支"', '支'],
        ['事件类型', '必填', '结婚、满月、生日、乔迁、丧事、升学、其他', '结婚'],
        ['日期', '必填', '事件日期，格式：YYYY-MM-DD', '2025-01-15'],
        ['备注', '选填', '补充说明，最多255个字符', '同事婚礼'],
    ]

    for row_idx, row_data in enumerate(help_data, start=1):
        for col_idx, value in enumerate(row_data, start=1):
            cell = help_sheet.cell(row=row_idx, column=col_idx, value=value)
            if row_idx == 1:
                cell.font = header_font_white
                cell.fill = header_fill
            cell.border = thin_border

    # 调整列宽
    column_widths = {'A': 12, 'B': 10, 'C': 10, 'D': 12, 'E': 14, 'F': 25}
    for col, width in column_widths.items():
        sheet.column_dimensions[col].width = width

    help_widths = {'A': 12, 'B': 10, 'C': 45, 'D': 15}
    for col, width in help_widths.items():
        help_sheet.column_dimensions[col].width = width

    return wb


if __name__ == '__main__':
    import os
    
    wb = generate_template()
    
    # 保存到多个位置
    paths = [
        '../miniprogram/static/礼金记录导入模板.xlsx',
        '../admin/public/礼金记录导入模板.xlsx',
    ]
    
    for path in paths:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        wb.save(path)
        print(f'✅ 模板已保存: {path}')
    
    print()
    print('模板包含:')
    print('  - 礼金记录工作表（带5条示例数据）')
    print('  - 填写说明工作表')
