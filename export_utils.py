"""
Export utilities for generating Excel and PDF reports of monthly summaries.
"""

import pandas as pd
from datetime import datetime
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

def export_to_excel(summary_data, year, month, prev_summary=None):
    """
    Export monthly summary to Excel format.
    
    Args:
        summary_data: Dictionary from get_monthly_summary()
        year: Year of the summary
        month: Month number (1-12)
        prev_summary: Previous month summary for comparison (optional)
    
    Returns:
        BytesIO: Excel file as bytes
    """
    output = BytesIO()
    
    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"{year}-{datetime(year, month, 1).strftime('%B')}"
    
    # Styles
    header_font = Font(bold=True, size=14, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    section_font = Font(bold=True, size=12, color="000000")
    section_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    center_align = Alignment(horizontal='center', vertical='center')
    right_align = Alignment(horizontal='right', vertical='center')
    
    row = 1
    
    # Title
    month_name = datetime(year, month, 1).strftime("%B %Y")
    ws.merge_cells(f'A{row}:D{row}')
    cell = ws[f'A{row}']
    cell.value = f"MONTHLY BUDGET & INVESTMENT SUMMARY - {month_name}"
    cell.font = Font(bold=True, size=16)
    cell.alignment = center_align
    row += 1
    
    ws.merge_cells(f'A{row}:D{row}')
    cell = ws[f'A{row}']
    cell.value = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    cell.font = Font(size=10, italic=True)
    cell.alignment = center_align
    row += 2
    
    # Summary Section
    ws.merge_cells(f'A{row}:D{row}')
    cell = ws[f'A{row}']
    cell.value = "SUMMARY"
    cell.font = section_font
    cell.fill = section_fill
    cell.alignment = center_align
    row += 1
    
    # Summary headers
    headers = ["Metric", "Amount (₹)", "Change from Previous Month", "Change %"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = border
    row += 1
    
    # Summary data
    metrics = [
        ("Total Income", summary_data['total_income']),
        ("Total Investments", summary_data['total_investments']),
        ("Total Bills/Expenses", summary_data['total_bills']),
        ("Net Savings", summary_data['savings'])
    ]
    
    if prev_summary:
        prev_values = [
            prev_summary['total_income'],
            prev_summary['total_investments'],
            prev_summary['total_bills'],
            prev_summary['savings']
        ]
    else:
        prev_values = [0, 0, 0, 0]
    
    for (metric_name, value), prev_val in zip(metrics, prev_values):
        change = value - prev_val
        change_pct = (change / prev_val * 100) if prev_val != 0 else 0
        
        ws.cell(row=row, column=1, value=metric_name).border = border
        ws.cell(row=row, column=2, value=f"₹{value:,.2f}").alignment = right_align
        ws.cell(row=row, column=2).border = border
        ws.cell(row=row, column=3, value=f"₹{change:,.2f}").alignment = right_align
        ws.cell(row=row, column=3).border = border
        ws.cell(row=row, column=4, value=f"{change_pct:+.1f}%").alignment = right_align
        ws.cell(row=row, column=4).border = border
        row += 1
    
    row += 1
    
    # Income Details
    ws.merge_cells(f'A{row}:D{row}')
    cell = ws[f'A{row}']
    cell.value = "INCOME DETAILS"
    cell.font = section_font
    cell.fill = section_fill
    cell.alignment = center_align
    row += 1
    
    income_headers = ["Date", "Source", "Amount (₹)"]
    for col, header in enumerate(income_headers, 1):
        cell = ws.cell(row=row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = border
    row += 1
    
    if not summary_data['income_df'].empty:
        for _, income_row in summary_data['income_df'].iterrows():
            ws.cell(row=row, column=1, value=income_row['date']).border = border
            ws.cell(row=row, column=2, value=income_row['source']).border = border
            ws.cell(row=row, column=3, value=f"₹{income_row['amount']:,.2f}").alignment = right_align
            ws.cell(row=row, column=3).border = border
            row += 1
    else:
        ws.merge_cells(f'A{row}:C{row}')
        ws.cell(row=row, column=1, value="No income records for this month").alignment = center_align
        row += 1
    
    row += 1
    
    # Investment Details
    ws.merge_cells(f'A{row}:D{row}')
    cell = ws[f'A{row}']
    cell.value = "INVESTMENT DETAILS"
    cell.font = section_font
    cell.fill = section_fill
    cell.alignment = center_align
    row += 1
    
    inv_headers = ["Date", "Type", "Scheme/Stock Name", "Amount (₹)"]
    for col, header in enumerate(inv_headers, 1):
        cell = ws.cell(row=row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = border
    row += 1
    
    if not summary_data['investments_df'].empty:
        for _, inv_row in summary_data['investments_df'].iterrows():
            ws.cell(row=row, column=1, value=inv_row['date']).border = border
            ws.cell(row=row, column=2, value=inv_row['type']).border = border
            ws.cell(row=row, column=3, value=inv_row['scheme_name']).border = border
            ws.cell(row=row, column=4, value=f"₹{inv_row['amount']:,.2f}").alignment = right_align
            ws.cell(row=row, column=4).border = border
            row += 1
    else:
        ws.merge_cells(f'A{row}:D{row}')
        ws.cell(row=row, column=1, value="No investment records for this month").alignment = center_align
        row += 1
    
    row += 1
    
    # Bills/Expenses Details
    ws.merge_cells(f'A{row}:E{row}')
    cell = ws[f'A{row}']
    cell.value = "BILLS & EXPENSES DETAILS"
    cell.font = section_font
    cell.fill = section_fill
    cell.alignment = center_align
    row += 1
    
    bill_headers = ["Date", "Category", "Description", "Amount (₹)", "Paid"]
    for col, header in enumerate(bill_headers, 1):
        cell = ws.cell(row=row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = border
    row += 1
    
    if not summary_data['bills_df'].empty:
        for _, bill_row in summary_data['bills_df'].iterrows():
            ws.cell(row=row, column=1, value=bill_row['date']).border = border
            ws.cell(row=row, column=2, value=bill_row['category']).border = border
            desc = bill_row.get('description', '') if pd.notna(bill_row.get('description')) else ''
            ws.cell(row=row, column=3, value=desc).border = border
            ws.cell(row=row, column=4, value=f"₹{bill_row['amount']:,.2f}").alignment = right_align
            ws.cell(row=row, column=4).border = border
            paid_status = "Yes" if bill_row.get('paid', True) else "No"
            ws.cell(row=row, column=5, value=paid_status).alignment = center_align
            ws.cell(row=row, column=5).border = border
            row += 1
    else:
        ws.merge_cells(f'A{row}:E{row}')
        ws.cell(row=row, column=1, value="No bill/expense records for this month").alignment = center_align
        row += 1
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    wb.save(output)
    output.seek(0)
    return output

def export_to_pdf(summary_data, year, month, prev_summary=None):
    """
    Export monthly summary to PDF format.
    
    Args:
        summary_data: Dictionary from get_monthly_summary()
        year: Year of the summary
        month: Month number (1-12)
        prev_summary: Previous month summary for comparison (optional)
    
    Returns:
        BytesIO: PDF file as bytes
    """
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=12,
        alignment=TA_CENTER
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#366092'),
        spaceAfter=10,
        spaceBefore=10
    )
    
    month_name = datetime(year, month, 1).strftime("%B %Y")
    
    # Title
    elements.append(Paragraph(f"MONTHLY BUDGET & INVESTMENT SUMMARY", title_style))
    elements.append(Paragraph(f"{month_name}", styles['Normal']))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                             styles['Italic']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Summary Section
    elements.append(Paragraph("SUMMARY", heading_style))
    
    summary_data_list = [
        ["Metric", "Amount (₹)", "Change from Previous Month", "Change %"]
    ]
    
    metrics = [
        ("Total Income", summary_data['total_income']),
        ("Total Investments", summary_data['total_investments']),
        ("Total Bills/Expenses", summary_data['total_bills']),
        ("Net Savings", summary_data['savings'])
    ]
    
    if prev_summary:
        prev_values = [
            prev_summary['total_income'],
            prev_summary['total_investments'],
            prev_summary['total_bills'],
            prev_summary['savings']
        ]
    else:
        prev_values = [0, 0, 0, 0]
    
    for (metric_name, value), prev_val in zip(metrics, prev_values):
        change = value - prev_val
        change_pct = (change / prev_val * 100) if prev_val != 0 else 0
        summary_data_list.append([
            metric_name,
            f"₹{value:,.2f}",
            f"₹{change:,.2f}",
            f"{change_pct:+.1f}%"
        ])
    
    summary_table = Table(summary_data_list, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
        ('ALIGN', (2, 1), (2, -1), 'RIGHT'),
        ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Income Details
    elements.append(Paragraph("INCOME DETAILS", heading_style))
    income_data = [["Date", "Source", "Amount (₹)"]]
    
    if not summary_data['income_df'].empty:
        for _, row in summary_data['income_df'].iterrows():
            income_data.append([
                str(row['date']),
                row['source'],
                f"₹{row['amount']:,.2f}"
            ])
    else:
        income_data.append(["No income records for this month", "", ""])
    
    income_table = Table(income_data, colWidths=[1.5*inch, 2.5*inch, 1.5*inch])
    income_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (2, 1), (2, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    elements.append(income_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Investment Details
    elements.append(Paragraph("INVESTMENT DETAILS", heading_style))
    inv_data = [["Date", "Type", "Scheme/Stock Name", "Amount (₹)"]]
    
    if not summary_data['investments_df'].empty:
        for _, row in summary_data['investments_df'].iterrows():
            inv_data.append([
                str(row['date']),
                row['type'],
                row['scheme_name'],
                f"₹{row['amount']:,.2f}"
            ])
    else:
        inv_data.append(["No investment records for this month", "", "", ""])
    
    inv_table = Table(inv_data, colWidths=[1.2*inch, 1.3*inch, 2*inch, 1.5*inch])
    inv_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    elements.append(inv_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Bills/Expenses Details
    elements.append(Paragraph("BILLS & EXPENSES DETAILS", heading_style))
    bills_data = [["Date", "Category", "Description", "Amount (₹)", "Paid"]]
    
    if not summary_data['bills_df'].empty:
        for _, row in summary_data['bills_df'].iterrows():
            desc = row.get('description', '') if pd.notna(row.get('description')) else ''
            paid_status = "Yes" if row.get('paid', True) else "No"
            bills_data.append([
                str(row['date']),
                row['category'],
                desc,
                f"₹{row['amount']:,.2f}",
                paid_status
            ])
    else:
        bills_data.append(["No bill/expense records for this month", "", "", "", ""])
    
    bills_table = Table(bills_data, colWidths=[1*inch, 1.2*inch, 1.8*inch, 1.2*inch, 0.8*inch])
    bills_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
    ]))
    elements.append(bills_table)
    
    # Build PDF
    doc.build(elements)
    output.seek(0)
    return output

