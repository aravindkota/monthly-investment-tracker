"""
Data utilities for managing budget and investment tracking data.
All data is stored locally in CSV files.
"""

import pandas as pd
import os
import uuid
from datetime import datetime
from pathlib import Path

# Create data directory if it doesn't exist
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# File paths
INCOME_FILE = DATA_DIR / "income.csv"
INVESTMENTS_FILE = DATA_DIR / "investments.csv"
BILLS_FILE = DATA_DIR / "bills.csv"

def init_data_files():
    """Initialize CSV files with headers if they don't exist."""
    if not INCOME_FILE.exists():
        pd.DataFrame(columns=["id", "date", "month", "year", "amount", "source"]).to_csv(
            INCOME_FILE, index=False
        )
    else:
        # Add ID column if it doesn't exist (for existing files)
        df = pd.read_csv(INCOME_FILE)
        if "id" not in df.columns:
            df.insert(0, "id", [str(uuid.uuid4()) for _ in range(len(df))])
            df.to_csv(INCOME_FILE, index=False)
    
    if not INVESTMENTS_FILE.exists():
        pd.DataFrame(columns=[
            "id", "date", "month", "year", "type", "scheme_name", "amount", 
            "units", "nav", "description"
        ]).to_csv(INVESTMENTS_FILE, index=False)
    else:
        df = pd.read_csv(INVESTMENTS_FILE)
        if "id" not in df.columns:
            df.insert(0, "id", [str(uuid.uuid4()) for _ in range(len(df))])
            df.to_csv(INVESTMENTS_FILE, index=False)
    
    if not BILLS_FILE.exists():
        pd.DataFrame(columns=[
            "id", "date", "month", "year", "category", "amount", "description", "paid"
        ]).to_csv(BILLS_FILE, index=False)
    else:
        df = pd.read_csv(BILLS_FILE)
        if "id" not in df.columns:
            df.insert(0, "id", [str(uuid.uuid4()) for _ in range(len(df))])
            df.to_csv(BILLS_FILE, index=False)

def add_income(amount, source, date=None):
    """Add income record."""
    if date is None:
        date = datetime.now()
    
    new_record = pd.DataFrame([{
        "id": str(uuid.uuid4()),
        "date": date.strftime("%Y-%m-%d"),
        "month": date.strftime("%B"),
        "year": date.year,
        "amount": float(amount),
        "source": source
    }])
    
    df = pd.read_csv(INCOME_FILE) if INCOME_FILE.exists() else pd.DataFrame(columns=["id", "date", "month", "year", "amount", "source"])
    df = pd.concat([df, new_record], ignore_index=True)
    df.to_csv(INCOME_FILE, index=False)
    return True

def update_income(record_id, amount, source, date):
    """Update income record."""
    df = pd.read_csv(INCOME_FILE) if INCOME_FILE.exists() else pd.DataFrame()
    if df.empty or record_id not in df["id"].values:
        return False
    
    idx = df[df["id"] == record_id].index[0]
    df.at[idx, "amount"] = float(amount)
    df.at[idx, "source"] = source
    df.at[idx, "date"] = date.strftime("%Y-%m-%d")
    df.at[idx, "month"] = date.strftime("%B")
    df.at[idx, "year"] = date.year
    
    df.to_csv(INCOME_FILE, index=False)
    return True

def delete_income(record_id):
    """Delete income record."""
    df = pd.read_csv(INCOME_FILE) if INCOME_FILE.exists() else pd.DataFrame()
    if df.empty:
        return False
    
    # Ensure ID column exists
    if "id" not in df.columns:
        return False
    
    # Convert both to string for reliable comparison
    df["id"] = df["id"].astype(str)
    record_id = str(record_id)
    
    # Check if record exists
    if record_id not in df["id"].values:
        return False
    
    # Count records before deletion
    initial_count = len(df)
    
    # Filter to keep only records that DON'T match the ID
    df = df[df["id"] != record_id].copy()
    
    # Verify only one record was deleted
    if len(df) != initial_count - 1:
        return False  # Something went wrong, don't save
    
    df.to_csv(INCOME_FILE, index=False)
    return True

def add_investment(investment_type, scheme_name, amount, units=None, nav=None, description="", date=None):
    """Add investment record."""
    if date is None:
        date = datetime.now()
    
    new_record = pd.DataFrame([{
        "id": str(uuid.uuid4()),
        "date": date.strftime("%Y-%m-%d"),
        "month": date.strftime("%B"),
        "year": date.year,
        "type": investment_type,
        "scheme_name": scheme_name,
        "amount": float(amount),
        "units": float(units) if units else None,
        "nav": float(nav) if nav else None,
        "description": description
    }])
    
    df = pd.read_csv(INVESTMENTS_FILE) if INVESTMENTS_FILE.exists() else pd.DataFrame(columns=["id", "date", "month", "year", "type", "scheme_name", "amount", "units", "nav", "description"])
    df = pd.concat([df, new_record], ignore_index=True)
    df.to_csv(INVESTMENTS_FILE, index=False)
    return True

def update_investment(record_id, investment_type, scheme_name, amount, units=None, nav=None, description="", date=None):
    """Update investment record."""
    df = pd.read_csv(INVESTMENTS_FILE) if INVESTMENTS_FILE.exists() else pd.DataFrame()
    if df.empty or record_id not in df["id"].values:
        return False
    
    idx = df[df["id"] == record_id].index[0]
    df.at[idx, "type"] = investment_type
    df.at[idx, "scheme_name"] = scheme_name
    df.at[idx, "amount"] = float(amount)
    df.at[idx, "units"] = float(units) if units else None
    df.at[idx, "nav"] = float(nav) if nav else None
    df.at[idx, "description"] = description
    df.at[idx, "date"] = date.strftime("%Y-%m-%d")
    df.at[idx, "month"] = date.strftime("%B")
    df.at[idx, "year"] = date.year
    
    df.to_csv(INVESTMENTS_FILE, index=False)
    return True

def delete_investment(record_id):
    """Delete investment record."""
    df = pd.read_csv(INVESTMENTS_FILE) if INVESTMENTS_FILE.exists() else pd.DataFrame()
    if df.empty:
        return False
    
    # Ensure ID column exists
    if "id" not in df.columns:
        return False
    
    # Convert both to string for reliable comparison
    df["id"] = df["id"].astype(str)
    record_id = str(record_id)
    
    # Check if record exists
    if record_id not in df["id"].values:
        return False
    
    # Count records before deletion
    initial_count = len(df)
    
    # Filter to keep only records that DON'T match the ID
    df = df[df["id"] != record_id].copy()
    
    # Verify only one record was deleted
    if len(df) != initial_count - 1:
        return False  # Something went wrong, don't save
    
    df.to_csv(INVESTMENTS_FILE, index=False)
    return True

def add_bill(category, amount, description="", paid=True, date=None):
    """Add bill/expense record."""
    if date is None:
        date = datetime.now()
    
    new_record = pd.DataFrame([{
        "id": str(uuid.uuid4()),
        "date": date.strftime("%Y-%m-%d"),
        "month": date.strftime("%B"),
        "year": date.year,
        "category": category,
        "amount": float(amount),
        "description": description,
        "paid": paid
    }])
    
    df = pd.read_csv(BILLS_FILE) if BILLS_FILE.exists() else pd.DataFrame(columns=["id", "date", "month", "year", "category", "amount", "description", "paid"])
    df = pd.concat([df, new_record], ignore_index=True)
    df.to_csv(BILLS_FILE, index=False)
    return True

def update_bill(record_id, category, amount, description="", paid=True, date=None):
    """Update bill/expense record."""
    df = pd.read_csv(BILLS_FILE) if BILLS_FILE.exists() else pd.DataFrame()
    if df.empty or record_id not in df["id"].values:
        return False
    
    idx = df[df["id"] == record_id].index[0]
    df.at[idx, "category"] = category
    df.at[idx, "amount"] = float(amount)
    df.at[idx, "description"] = description
    df.at[idx, "paid"] = paid
    df.at[idx, "date"] = date.strftime("%Y-%m-%d")
    df.at[idx, "month"] = date.strftime("%B")
    df.at[idx, "year"] = date.year
    
    df.to_csv(BILLS_FILE, index=False)
    return True

def delete_bill(record_id):
    """Delete bill/expense record."""
    df = pd.read_csv(BILLS_FILE) if BILLS_FILE.exists() else pd.DataFrame()
    if df.empty:
        return False
    
    # Ensure ID column exists
    if "id" not in df.columns:
        return False
    
    # Convert both to string for reliable comparison
    df["id"] = df["id"].astype(str)
    record_id = str(record_id)
    
    # Check if record exists
    if record_id not in df["id"].values:
        return False
    
    # Count records before deletion
    initial_count = len(df)
    
    # Filter to keep only records that DON'T match the ID
    df = df[df["id"] != record_id].copy()
    
    # Verify only one record was deleted
    if len(df) != initial_count - 1:
        return False  # Something went wrong, don't save
    
    df.to_csv(BILLS_FILE, index=False)
    return True

def get_monthly_summary(year, month):
    """Get summary for a specific month."""
    income_df = pd.read_csv(INCOME_FILE) if INCOME_FILE.exists() else pd.DataFrame()
    investments_df = pd.read_csv(INVESTMENTS_FILE) if INVESTMENTS_FILE.exists() else pd.DataFrame()
    bills_df = pd.read_csv(BILLS_FILE) if BILLS_FILE.exists() else pd.DataFrame()
    
    # Filter by month and year
    month_name = datetime.strptime(f"{year}-{month:02d}-01", "%Y-%m-%d").strftime("%B")
    
    income_month = income_df[(income_df["year"] == year) & (income_df["month"] == month_name)]
    investments_month = investments_df[(investments_df["year"] == year) & (investments_df["month"] == month_name)]
    bills_month = bills_df[(bills_df["year"] == year) & (bills_df["month"] == month_name)]
    
    total_income = income_month["amount"].sum() if not income_month.empty else 0
    total_investments = investments_month["amount"].sum() if not investments_month.empty else 0
    total_bills = bills_month["amount"].sum() if not bills_month.empty else 0
    savings = total_income - total_bills - total_investments
    
    return {
        "total_income": total_income,
        "total_investments": total_investments,
        "total_bills": total_bills,
        "savings": savings,
        "income_df": income_month,
        "investments_df": investments_month,
        "bills_df": bills_month
    }

def get_all_data():
    """Get all data for analysis."""
    income_df = pd.read_csv(INCOME_FILE) if INCOME_FILE.exists() else pd.DataFrame()
    investments_df = pd.read_csv(INVESTMENTS_FILE) if INVESTMENTS_FILE.exists() else pd.DataFrame()
    bills_df = pd.read_csv(BILLS_FILE) if BILLS_FILE.exists() else pd.DataFrame()
    
    return income_df, investments_df, bills_df

def get_investment_summary():
    """Get investment summary by type."""
    investments_df = pd.read_csv(INVESTMENTS_FILE) if INVESTMENTS_FILE.exists() else pd.DataFrame()
    
    if investments_df.empty:
        return pd.DataFrame()
    
    summary = investments_df.groupby("type").agg({
        "amount": "sum",
        "scheme_name": "count"
    }).rename(columns={"amount": "total_amount", "scheme_name": "count"})
    
    return summary

def get_previous_month_summary(year, month):
    """Get summary for the previous month for comparison."""
    if month == 1:
        prev_year = year - 1
        prev_month = 12
    else:
        prev_year = year
        prev_month = month - 1
    
    return get_monthly_summary(prev_year, prev_month)

