"""
Google Sheets export functionality for monthly budget summaries.
Requires Google Sheets API credentials (service account JSON file).
"""

import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from datetime import datetime
from pathlib import Path
import os

# Scope for Google Sheets API
SCOPE = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

def get_google_sheets_client(credentials_path):
    """Initialize and return Google Sheets client."""
    try:
        creds = Credentials.from_service_account_file(credentials_path, scopes=SCOPE)
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        raise Exception(f"Failed to authenticate with Google Sheets: {str(e)}")

def export_monthly_summary_to_sheets(
    summary_data,
    year,
    month,
    sheet_id,
    credentials_path,
    worksheet_name=None
):
    """
    Export monthly summary to Google Sheets.
    
    Args:
        summary_data: Dictionary from get_monthly_summary()
        year: Year of the summary
        month: Month number (1-12)
        sheet_id: Google Sheet ID (from the sheet URL)
        credentials_path: Path to service account JSON file
        worksheet_name: Name of worksheet to create/update (default: YYYY-MM format)
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Get client
        client = get_google_sheets_client(credentials_path)
        
        # Open the spreadsheet
        spreadsheet = client.open_by_key(sheet_id)
        
        # Create worksheet name if not provided
        if worksheet_name is None:
            month_name = datetime(year, month, 1).strftime("%B")
            worksheet_name = f"{year}-{month_name}"
        
        # Try to get existing worksheet or create new one
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
            # Clear existing data
            worksheet.clear()
        except gspread.exceptions.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=100, cols=10)
        
        # Prepare data for export
        month_name = datetime(year, month, 1).strftime("%B %Y")
        
        # Header section
        header_data = [
            ["MONTHLY BUDGET & INVESTMENT SUMMARY"],
            [f"Month: {month_name}"],
            [f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"],
            [""],  # Empty row
        ]
        
        # Summary metrics
        summary_metrics = [
            ["SUMMARY"],
            ["Metric", "Amount (₹)", "Change from Previous Month"],
            ["Total Income", f"{summary_data['total_income']:,.2f}", 
             f"{summary_data['total_income'] - summary_data.get('prev_income', 0):,.2f}"],
            ["Total Investments", f"{summary_data['total_investments']:,.2f}",
             f"{summary_data['total_investments'] - summary_data.get('prev_investments', 0):,.2f}"],
            ["Total Bills/Expenses", f"{summary_data['total_bills']:,.2f}",
             f"{summary_data['total_bills'] - summary_data.get('prev_bills', 0):,.2f}"],
            ["Net Savings", f"{summary_data['savings']:,.2f}",
             f"{summary_data['savings'] - summary_data.get('prev_savings', 0):,.2f}"],
            [""],  # Empty row
        ]
        
        # Income details
        income_data = [["INCOME DETAILS"]]
        income_data.append(["Date", "Source", "Amount (₹)"])
        if not summary_data['income_df'].empty:
            for _, row in summary_data['income_df'].iterrows():
                income_data.append([
                    row['date'],
                    row['source'],
                    f"{row['amount']:,.2f}"
                ])
        else:
            income_data.append(["No income records for this month"])
        income_data.append([""])  # Empty row
        
        # Investment details
        investment_data = [["INVESTMENT DETAILS"]]
        investment_data.append(["Date", "Type", "Scheme/Stock Name", "Amount (₹)"])
        if not summary_data['investments_df'].empty:
            for _, row in summary_data['investments_df'].iterrows():
                investment_data.append([
                    row['date'],
                    row['type'],
                    row['scheme_name'],
                    f"{row['amount']:,.2f}"
                ])
        else:
            investment_data.append(["No investment records for this month"])
        investment_data.append([""])  # Empty row
        
        # Bills/Expenses details
        bills_data = [["BILLS & EXPENSES DETAILS"]]
        bills_data.append(["Date", "Category", "Description", "Amount (₹)", "Paid"])
        if not summary_data['bills_df'].empty:
            for _, row in summary_data['bills_df'].iterrows():
                bills_data.append([
                    row['date'],
                    row['category'],
                    row.get('description', '') if pd.notna(row.get('description')) else '',
                    f"{row['amount']:,.2f}",
                    "Yes" if row.get('paid', True) else "No"
                ])
        else:
            bills_data.append(["No bill/expense records for this month"])
        
        # Combine all data
        all_data = header_data + summary_metrics + income_data + investment_data + bills_data
        
        # Write to worksheet
        worksheet.update('A1', all_data)
        
        # Format the header and section headers
        worksheet.format('A1', {'textFormat': {'bold': True, 'fontSize': 14}})
        
        # Format section headers (SUMMARY, INCOME DETAILS, etc.)
        summary_row = len(header_data) + 1
        income_row = len(header_data) + len(summary_metrics) + 1
        investment_row = income_row + len(income_data)
        bills_row = investment_row + len(investment_data)
        
        worksheet.format(f'A{summary_row}', {'textFormat': {'bold': True}})
        worksheet.format(f'A{income_row}', {'textFormat': {'bold': True}})
        worksheet.format(f'A{investment_row}', {'textFormat': {'bold': True}})
        worksheet.format(f'A{bills_row}', {'textFormat': {'bold': True}})
        
        # Format header rows (column names)
        worksheet.format(f'A{summary_row + 1}:C{summary_row + 1}', {'textFormat': {'bold': True}})
        worksheet.format(f'A{income_row + 1}:C{income_row + 1}', {'textFormat': {'bold': True}})
        worksheet.format(f'A{investment_row + 1}:D{investment_row + 1}', {'textFormat': {'bold': True}})
        worksheet.format(f'A{bills_row + 1}:E{bills_row + 1}', {'textFormat': {'bold': True}})
        
        return True
        
    except Exception as e:
        raise Exception(f"Failed to export to Google Sheets: {str(e)}")

