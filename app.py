"""
Monthly Investment & Budget Tracker Dashboard
Built with Streamlit - runs locally, completely free
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import data_utils
import sheets_export
import export_utils
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Monthly Budget & Investment Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize data files
data_utils.init_data_files()

# Initialize session state for preventing duplicate submissions
# These will be set when processing forms to prevent duplicate entries

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<h1 class="main-header">💰 Monthly Budget & Investment Tracker</h1>', unsafe_allow_html=True)

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Choose a page",
    ["📊 Dashboard", "➕ Add Income", "💼 Add Investment", "💳 Add Bill/Expense", "✏️ Edit/Delete Entries", "📈 Analytics", "📤 Export to Google Sheets"]
)

# Get current month and year
current_date = datetime.now()
current_year = current_date.year
current_month = current_date.month

# Dashboard Page
if page == "📊 Dashboard":
    st.header("Monthly Overview")
    
    # Month and Year selector
    col1, col2 = st.columns(2)
    with col1:
        selected_year = st.selectbox("Select Year", range(2020, current_year + 2), index=current_year - 2020)
    with col2:
        selected_month = st.selectbox(
            "Select Month",
            range(1, 13),
            index=current_month - 1,
            format_func=lambda x: datetime(2024, x, 1).strftime("%B")
        )
    
    # Get monthly summary
    summary = data_utils.get_monthly_summary(selected_year, selected_month)
    prev_summary = data_utils.get_previous_month_summary(selected_year, selected_month)
    
    # Download buttons
    st.subheader("📥 Download Reports")
    col1, col2 = st.columns(2)
    
    month_name = datetime(selected_year, selected_month, 1).strftime("%B_%Y")
    
    with col1:
        # Excel download
        excel_file = export_utils.export_to_excel(summary, selected_year, selected_month, prev_summary)
        st.download_button(
            label="📊 Download as Excel",
            data=excel_file,
            file_name=f"Monthly_Summary_{month_name}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    
    with col2:
        # PDF download
        pdf_file = export_utils.export_to_pdf(summary, selected_year, selected_month, prev_summary)
        st.download_button(
            label="📄 Download as PDF",
            data=pdf_file,
            file_name=f"Monthly_Summary_{month_name}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    
    st.divider()
    
    # Calculate month-over-month changes
    income_change = summary['total_income'] - prev_summary['total_income']
    investment_change = summary['total_investments'] - prev_summary['total_investments']
    bills_change = summary['total_bills'] - prev_summary['total_bills']
    savings_change = summary['savings'] - prev_summary['savings']
    
    # Display key metrics with month-over-month changes
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Income", 
            f"₹{summary['total_income']:,.2f}",
            delta=f"₹{income_change:,.2f}" if income_change != 0 else None
        )
    with col2:
        st.metric(
            "Total Investments", 
            f"₹{summary['total_investments']:,.2f}",
            delta=f"₹{investment_change:,.2f}" if investment_change != 0 else None
        )
    with col3:
        st.metric(
            "Total Bills/Expenses", 
            f"₹{summary['total_bills']:,.2f}",
            delta=f"₹{bills_change:,.2f}" if bills_change != 0 else None
        )
    with col4:
        st.metric(
            "Net Savings", 
            f"₹{summary['savings']:,.2f}",
            delta=f"₹{savings_change:,.2f}" if savings_change != 0 else None
        )
    
    # Show month-over-month percentage changes
    if prev_summary['total_income'] > 0 or prev_summary['total_investments'] > 0 or prev_summary['total_bills'] > 0:
        st.subheader("📊 Month-over-Month Changes")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if prev_summary['total_income'] > 0:
                income_pct = (income_change / prev_summary['total_income']) * 100
                st.metric("Income Change", f"{income_pct:+.1f}%")
            else:
                st.metric("Income Change", "N/A")
        
        with col2:
            if prev_summary['total_investments'] > 0:
                inv_pct = (investment_change / prev_summary['total_investments']) * 100
                st.metric("Investment Change", f"{inv_pct:+.1f}%")
            else:
                st.metric("Investment Change", "N/A")
        
        with col3:
            if prev_summary['total_bills'] > 0:
                bills_pct = (bills_change / prev_summary['total_bills']) * 100
                st.metric("Expenses Change", f"{bills_pct:+.1f}%")
            else:
                st.metric("Expenses Change", "N/A")
        
        with col4:
            if prev_summary['savings'] != 0:
                savings_pct = (savings_change / abs(prev_summary['savings'])) * 100 if prev_summary['savings'] != 0 else 0
                st.metric("Savings Change", f"{savings_pct:+.1f}%")
            else:
                st.metric("Savings Change", "N/A")
    
    st.divider()
    
    # Display detailed tables
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📥 Income Details")
        if not summary['income_df'].empty:
            display_df = summary['income_df'][['date', 'source', 'amount']].copy()
            st.dataframe(
                display_df.style.format({
                    'amount': '₹{:.2f}'
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No income records for this month")
    
    with col2:
        st.subheader("💼 Investment Details")
        if not summary['investments_df'].empty:
            display_df = summary['investments_df'][['date', 'type', 'scheme_name', 'amount']].copy()
            st.dataframe(
                display_df.style.format({
                    'amount': '₹{:.2f}'
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No investment records for this month")
    
    st.subheader("💳 Bills & Expenses")
    if not summary['bills_df'].empty:
        display_df = summary['bills_df'][['date', 'category', 'description', 'amount', 'paid']].copy()
        st.dataframe(
            display_df.style.format({
                'amount': '₹{:.2f}'
            }),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No bill/expense records for this month")
    
    # Pie chart for expense breakdown
    if not summary['bills_df'].empty:
        st.subheader("Expense Breakdown by Category")
        expense_by_category = summary['bills_df'].groupby('category')['amount'].sum().reset_index()
        fig = px.pie(
            expense_by_category,
            values='amount',
            names='category',
            title="Expenses by Category"
        )
        st.plotly_chart(fig, use_container_width=True)

# Add Income Page
elif page == "➕ Add Income":
    st.header("Add Monthly Income")
    
    # Show previous income entries
    income_df, _, _ = data_utils.get_all_data()
    if not income_df.empty:
        st.subheader("📋 Previous Income Entries")
        # Show last 10 entries
        recent_income = income_df.tail(10).sort_values('date', ascending=False)
        st.dataframe(
            recent_income[['date', 'source', 'amount']].style.format({
                'amount': '₹{:.2f}'
            }),
            use_container_width=True,
            hide_index=True
        )
        st.divider()
    
    with st.form("income_form"):
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Amount (₹)", min_value=0.0, step=1000.0, format="%.2f")
        with col2:
            source = st.text_input("Income Source", placeholder="e.g., Salary, Freelance, Business")
        
        date = st.date_input("Date", value=current_date)
        
        submitted = st.form_submit_button("Add Income", type="primary")
        
        if submitted:
            if amount > 0 and source:
                # Check if we just processed this submission (prevent duplicate on rerun)
                form_key = f"income_form_{amount}_{source}_{date}"
                
                if 'processed_forms' not in st.session_state:
                    st.session_state.processed_forms = set()
                
                if form_key not in st.session_state.processed_forms:
                    # Mark as processed BEFORE adding (prevents duplicate on rerun)
                    st.session_state.processed_forms.add(form_key)
                    # Add the entry
                    data_utils.add_income(amount, source, date)
                    st.success(f"✅ Income of ₹{amount:,.2f} from {source} added successfully!")
                    # Keep the key in processed_forms to prevent duplicate processing
                    # It will be cleared when the form naturally resets on rerun
                    st.rerun()
                # If already processed, skip (prevents duplicate entries from rerun)
            else:
                st.error("Please fill in all required fields")

# Add Investment Page
elif page == "💼 Add Investment":
    st.header("Add Investment")
    
    # Show previous investment entries
    _, investments_df, _ = data_utils.get_all_data()
    if not investments_df.empty:
        st.subheader("📋 Previous Investment Entries")
        # Show last 10 entries
        recent_investments = investments_df.tail(10).sort_values('date', ascending=False)
        st.dataframe(
            recent_investments[['date', 'type', 'scheme_name', 'amount']].style.format({
                'amount': '₹{:.2f}'
            }),
            use_container_width=True,
            hide_index=True
        )
        st.divider()
    
    with st.form("investment_form"):
        investment_type = st.selectbox(
            "Investment Type",
            ["Mutual Fund", "Stocks", "ETF", "Bank Deposit", "PPF", "EPF", "NPS", "Other"]
        )
        
        scheme_name = st.text_input(
            "Scheme/Stock Name",
            placeholder="e.g., HDFC Equity Fund, Reliance Industries, SBI FD"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Investment Amount (₹)", min_value=0.0, step=1000.0, format="%.2f")
        with col2:
            units = st.number_input("Units/Shares (Optional)", min_value=0.0, step=0.01, format="%.2f", value=0.0)
        
        col3, col4 = st.columns(2)
        with col3:
            nav = st.number_input("NAV/Price per Unit (Optional)", min_value=0.0, step=0.01, format="%.2f", value=0.0)
        with col4:
            date = st.date_input("Date", value=current_date)
        
        description = st.text_area("Description (Optional)", placeholder="Additional notes...")
        
        submitted = st.form_submit_button("Add Investment", type="primary")
        
        if submitted:
            if amount > 0 and scheme_name:
                # Check if we just processed this submission
                form_key = f"investment_form_{investment_type}_{scheme_name}_{amount}_{date}"
                
                if 'processed_forms' not in st.session_state:
                    st.session_state.processed_forms = set()
                
                if form_key not in st.session_state.processed_forms:
                    # Mark as processed BEFORE adding
                    st.session_state.processed_forms.add(form_key)
                    # Add the entry
                    data_utils.add_investment(
                        investment_type, scheme_name, amount,
                        units if units > 0 else None,
                        nav if nav > 0 else None,
                        description,
                        date
                    )
                    st.success(f"✅ Investment of ₹{amount:,.2f} in {scheme_name} added successfully!")
                    # Keep the key to prevent duplicate processing
                    st.rerun()
                # If already processed, skip
            else:
                st.error("Please fill in Investment Type, Scheme Name, and Amount")

# Add Bill/Expense Page
elif page == "💳 Add Bill/Expense":
    st.header("Add Bill or Expense")
    
    # Show previous bill entries
    _, _, bills_df = data_utils.get_all_data()
    if not bills_df.empty:
        st.subheader("📋 Previous Bill/Expense Entries")
        # Show last 10 entries
        recent_bills = bills_df.tail(10).sort_values('date', ascending=False)
        st.dataframe(
            recent_bills[['date', 'category', 'description', 'amount', 'paid']].style.format({
                'amount': '₹{:.2f}'
            }),
            use_container_width=True,
            hide_index=True
        )
        st.divider()
    
    with st.form("bill_form"):
        category = st.selectbox(
            "Category",
            [
                "Utilities", "Rent", "Groceries", "Transportation", "Healthcare",
                "Education", "Entertainment", "Insurance", "EMI/Loan", "Shopping",
                "Food & Dining", "Internet/Phone", "Other"
            ]
        )
        
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Amount (₹)", min_value=0.0, step=100.0, format="%.2f")
        with col2:
            date = st.date_input("Date", value=current_date)
        
        description = st.text_input("Description", placeholder="e.g., Electricity bill, Grocery shopping")
        
        paid = st.checkbox("Paid", value=True)
        
        submitted = st.form_submit_button("Add Bill/Expense", type="primary")
        
        if submitted:
            if amount > 0:
                # Check if we just processed this submission
                form_key = f"bill_form_{category}_{amount}_{description}_{date}_{paid}"
                
                if 'processed_forms' not in st.session_state:
                    st.session_state.processed_forms = set()
                
                if form_key not in st.session_state.processed_forms:
                    # Mark as processed BEFORE adding
                    st.session_state.processed_forms.add(form_key)
                    # Add the entry
                    data_utils.add_bill(category, amount, description, paid, date)
                    status = "paid" if paid else "pending"
                    st.success(f"✅ Bill/Expense of ₹{amount:,.2f} ({status}) added successfully!")
                    # Keep the key to prevent duplicate processing
                    st.rerun()
                # If already processed, skip
            else:
                st.error("Please enter a valid amount")

# Edit/Delete Entries Page
elif page == "✏️ Edit/Delete Entries":
    st.header("Edit or Delete Entries")
    
    entry_type = st.radio(
        "Select Entry Type",
        ["Income", "Investment", "Bill/Expense"],
        horizontal=True
    )
    
    st.divider()
    
    if entry_type == "Income":
        income_df, _, _ = data_utils.get_all_data()
        if income_df.empty:
            st.info("No income entries found.")
        else:
            # Sort by date descending
            income_df = income_df.sort_values('date', ascending=False)
            
            st.subheader("Select Income Entry to Edit/Delete")
            selected_idx = st.selectbox(
                "Choose an entry",
                range(len(income_df)),
                format_func=lambda x: f"{income_df.iloc[x]['date']} - {income_df.iloc[x]['source']} - ₹{income_df.iloc[x]['amount']:,.2f}"
            )
            
            if selected_idx is not None:
                selected_entry = income_df.iloc[selected_idx]
                
                with st.form("edit_income_form"):
                    st.write("**Edit Entry:**")
                    col1, col2 = st.columns(2)
                    with col1:
                        edit_amount = st.number_input("Amount (₹)", min_value=0.0, step=1000.0, format="%.2f", value=float(selected_entry['amount']))
                    with col2:
                        edit_source = st.text_input("Income Source", value=selected_entry['source'])
                    
                    edit_date = st.date_input("Date", value=datetime.strptime(selected_entry['date'], "%Y-%m-%d").date())
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        update_btn = st.form_submit_button("Update Entry", type="primary")
                    with col2:
                        delete_btn = st.form_submit_button("Delete Entry", type="secondary")
                    
                    if update_btn:
                        if edit_amount > 0 and edit_source:
                            if data_utils.update_income(selected_entry['id'], edit_amount, edit_source, edit_date):
                                st.success("✅ Entry updated successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to update entry.")
                        else:
                            st.error("Please fill in all required fields.")
                    
                    if delete_btn:
                        # Get the ID and ensure it's a string
                        entry_id = str(selected_entry['id'])
                        
                        # Prevent duplicate delete operations
                        delete_key = f"delete_income_{entry_id}"
                        if 'delete_operations' not in st.session_state:
                            st.session_state.delete_operations = set()
                        
                        if delete_key not in st.session_state.delete_operations:
                            st.session_state.delete_operations.add(delete_key)
                            
                            if data_utils.delete_income(entry_id):
                                st.success("✅ Entry deleted successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to delete entry.")
                                # Remove from set if deletion failed
                                st.session_state.delete_operations.discard(delete_key)
                        # If already processed, skip
    
    elif entry_type == "Investment":
        _, investments_df, _ = data_utils.get_all_data()
        if investments_df.empty:
            st.info("No investment entries found.")
        else:
            investments_df = investments_df.sort_values('date', ascending=False)
            
            st.subheader("Select Investment Entry to Edit/Delete")
            selected_idx = st.selectbox(
                "Choose an entry",
                range(len(investments_df)),
                format_func=lambda x: f"{investments_df.iloc[x]['date']} - {investments_df.iloc[x]['type']} - {investments_df.iloc[x]['scheme_name']} - ₹{investments_df.iloc[x]['amount']:,.2f}"
            )
            
            if selected_idx is not None:
                selected_entry = investments_df.iloc[selected_idx]
                
                with st.form("edit_investment_form"):
                    st.write("**Edit Entry:**")
                    investment_types = ["Mutual Fund", "Stocks", "ETF", "Bank Deposit", "PPF", "EPF", "NPS", "Other"]
                    try:
                        type_index = investment_types.index(selected_entry['type'])
                    except ValueError:
                        type_index = 7  # Default to "Other"
                    
                    edit_type = st.selectbox(
                        "Investment Type",
                        investment_types,
                        index=type_index
                    )
                    
                    edit_scheme = st.text_input("Scheme/Stock Name", value=selected_entry['scheme_name'])
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        edit_amount = st.number_input("Investment Amount (₹)", min_value=0.0, step=1000.0, format="%.2f", value=float(selected_entry['amount']))
                    with col2:
                        edit_units = st.number_input("Units/Shares (Optional)", min_value=0.0, step=0.01, format="%.2f", value=float(selected_entry['units']) if pd.notna(selected_entry['units']) else 0.0)
                    
                    col3, col4 = st.columns(2)
                    with col3:
                        edit_nav = st.number_input("NAV/Price per Unit (Optional)", min_value=0.0, step=0.01, format="%.2f", value=float(selected_entry['nav']) if pd.notna(selected_entry['nav']) else 0.0)
                    with col4:
                        edit_date = st.date_input("Date", value=datetime.strptime(selected_entry['date'], "%Y-%m-%d").date())
                    
                    edit_description = st.text_area("Description (Optional)", value=selected_entry['description'] if pd.notna(selected_entry['description']) else "")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        update_btn = st.form_submit_button("Update Entry", type="primary")
                    with col2:
                        delete_btn = st.form_submit_button("Delete Entry", type="secondary")
                    
                    if update_btn:
                        if edit_amount > 0 and edit_scheme:
                            if data_utils.update_investment(
                                selected_entry['id'], edit_type, edit_scheme, edit_amount,
                                edit_units if edit_units > 0 else None,
                                edit_nav if edit_nav > 0 else None,
                                edit_description,
                                edit_date
                            ):
                                st.success("✅ Entry updated successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to update entry.")
                        else:
                            st.error("Please fill in all required fields.")
                    
                    if delete_btn:
                        # Get the ID and ensure it's a string
                        entry_id = str(selected_entry['id'])
                        
                        # Prevent duplicate delete operations
                        delete_key = f"delete_investment_{entry_id}"
                        if 'delete_operations' not in st.session_state:
                            st.session_state.delete_operations = set()
                        
                        if delete_key not in st.session_state.delete_operations:
                            st.session_state.delete_operations.add(delete_key)
                            
                            if data_utils.delete_investment(entry_id):
                                st.success("✅ Entry deleted successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to delete entry.")
                                # Remove from set if deletion failed
                                st.session_state.delete_operations.discard(delete_key)
                        # If already processed, skip (prevents duplicate deletion)
    
    elif entry_type == "Bill/Expense":
        _, _, bills_df = data_utils.get_all_data()
        if bills_df.empty:
            st.info("No bill/expense entries found.")
        else:
            bills_df = bills_df.sort_values('date', ascending=False)
            
            st.subheader("Select Bill/Expense Entry to Edit/Delete")
            selected_idx = st.selectbox(
                "Choose an entry",
                range(len(bills_df)),
                format_func=lambda x: f"{bills_df.iloc[x]['date']} - {bills_df.iloc[x]['category']} - {bills_df.iloc[x]['description']} - ₹{bills_df.iloc[x]['amount']:,.2f}"
            )
            
            if selected_idx is not None:
                selected_entry = bills_df.iloc[selected_idx]
                
                with st.form("edit_bill_form"):
                    st.write("**Edit Entry:**")
                    edit_category = st.selectbox(
                        "Category",
                        [
                            "Utilities", "Rent", "Groceries", "Transportation", "Healthcare",
                            "Education", "Entertainment", "Insurance", "EMI/Loan", "Shopping",
                            "Food & Dining", "Internet/Phone", "Other"
                        ],
                        index=[
                            "Utilities", "Rent", "Groceries", "Transportation", "Healthcare",
                            "Education", "Entertainment", "Insurance", "EMI/Loan", "Shopping",
                            "Food & Dining", "Internet/Phone", "Other"
                        ].index(selected_entry['category']) if selected_entry['category'] in [
                            "Utilities", "Rent", "Groceries", "Transportation", "Healthcare",
                            "Education", "Entertainment", "Insurance", "EMI/Loan", "Shopping",
                            "Food & Dining", "Internet/Phone", "Other"
                        ] else 12
                    )
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        edit_amount = st.number_input("Amount (₹)", min_value=0.0, step=100.0, format="%.2f", value=float(selected_entry['amount']))
                    with col2:
                        edit_date = st.date_input("Date", value=datetime.strptime(selected_entry['date'], "%Y-%m-%d").date())
                    
                    edit_description = st.text_input("Description", value=selected_entry['description'] if pd.notna(selected_entry['description']) else "")
                    edit_paid = st.checkbox("Paid", value=bool(selected_entry['paid']))
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        update_btn = st.form_submit_button("Update Entry", type="primary")
                    with col2:
                        delete_btn = st.form_submit_button("Delete Entry", type="secondary")
                    
                    if update_btn:
                        if edit_amount > 0:
                            if data_utils.update_bill(selected_entry['id'], edit_category, edit_amount, edit_description, edit_paid, edit_date):
                                st.success("✅ Entry updated successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to update entry.")
                        else:
                            st.error("Please enter a valid amount.")
                    
                    if delete_btn:
                        # Get the ID and ensure it's a string
                        entry_id = str(selected_entry['id'])
                        
                        # Prevent duplicate delete operations
                        delete_key = f"delete_bill_{entry_id}"
                        if 'delete_operations' not in st.session_state:
                            st.session_state.delete_operations = set()
                        
                        if delete_key not in st.session_state.delete_operations:
                            st.session_state.delete_operations.add(delete_key)
                            
                            if data_utils.delete_bill(entry_id):
                                st.success("✅ Entry deleted successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to delete entry.")
                                # Remove from set if deletion failed
                                st.session_state.delete_operations.discard(delete_key)
                        # If already processed, skip

# Analytics Page
elif page == "📈 Analytics":
    st.header("Analytics & Insights")
    
    income_df, investments_df, bills_df = data_utils.get_all_data()
    
    if income_df.empty and investments_df.empty and bills_df.empty:
        st.info("No data available yet. Start adding income, investments, and bills to see analytics.")
    else:
        # Time series analysis
        st.subheader("Monthly Trends")
        
        # Prepare data for time series
        if not income_df.empty:
            income_df['date'] = pd.to_datetime(income_df['date'])
            income_monthly = income_df.groupby([income_df['date'].dt.to_period('M')])['amount'].sum().reset_index()
            income_monthly['date'] = income_monthly['date'].astype(str)
        
        if not investments_df.empty:
            investments_df['date'] = pd.to_datetime(investments_df['date'])
            investments_monthly = investments_df.groupby([investments_df['date'].dt.to_period('M')])['amount'].sum().reset_index()
            investments_monthly['date'] = investments_monthly['date'].astype(str)
        
        if not bills_df.empty:
            bills_df['date'] = pd.to_datetime(bills_df['date'])
            bills_monthly = bills_df.groupby([bills_df['date'].dt.to_period('M')])['amount'].sum().reset_index()
            bills_monthly['date'] = bills_monthly['date'].astype(str)
        
        # Combined time series chart
        fig = go.Figure()
        
        if not income_df.empty:
            fig.add_trace(go.Scatter(
                x=income_monthly['date'],
                y=income_monthly['amount'],
                mode='lines+markers',
                name='Income',
                line=dict(color='green', width=2)
            ))
        
        if not investments_df.empty:
            fig.add_trace(go.Scatter(
                x=investments_monthly['date'],
                y=investments_monthly['amount'],
                mode='lines+markers',
                name='Investments',
                line=dict(color='blue', width=2)
            ))
        
        if not bills_df.empty:
            fig.add_trace(go.Scatter(
                x=bills_monthly['date'],
                y=bills_monthly['amount'],
                mode='lines+markers',
                name='Bills/Expenses',
                line=dict(color='red', width=2)
            ))
        
        fig.update_layout(
            title="Monthly Income, Investments, and Expenses Trend",
            xaxis_title="Month",
            yaxis_title="Amount (₹)",
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Investment analysis
        if not investments_df.empty:
            st.subheader("Investment Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Investment by type
                investment_summary = data_utils.get_investment_summary()
                if not investment_summary.empty:
                    fig = px.bar(
                        investment_summary.reset_index(),
                        x='type',
                        y='total_amount',
                        title="Total Investment by Type",
                        labels={'total_amount': 'Amount (₹)', 'type': 'Investment Type'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Top investment schemes
                top_schemes = investments_df.groupby('scheme_name')['amount'].sum().sort_values(ascending=False).head(10)
                if not top_schemes.empty:
                    fig = px.bar(
                        x=top_schemes.values,
                        y=top_schemes.index,
                        orientation='h',
                        title="Top 10 Investment Schemes",
                        labels={'x': 'Total Amount (₹)', 'y': 'Scheme Name'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
        
        # Expense analysis
        if not bills_df.empty:
            st.subheader("Expense Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Expenses by category
                expense_by_category = bills_df.groupby('category')['amount'].sum().sort_values(ascending=False)
                fig = px.pie(
                    values=expense_by_category.values,
                    names=expense_by_category.index,
                    title="Total Expenses by Category"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Monthly expense trend
                bills_monthly = bills_df.groupby([bills_df['date'].dt.to_period('M')])['amount'].sum()
                fig = px.line(
                    x=bills_monthly.index.astype(str),
                    y=bills_monthly.values,
                    title="Monthly Expense Trend",
                    labels={'x': 'Month', 'y': 'Amount (₹)'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Summary statistics
        st.subheader("Summary Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        total_income = income_df['amount'].sum() if not income_df.empty else 0
        total_investments = investments_df['amount'].sum() if not investments_df.empty else 0
        total_bills = bills_df['amount'].sum() if not bills_df.empty else 0
        net_savings = total_income - total_bills - total_investments
        
        with col1:
            st.metric("Total Income (All Time)", f"₹{total_income:,.2f}")
        with col2:
            st.metric("Total Investments (All Time)", f"₹{total_investments:,.2f}")
        with col3:
            st.metric("Total Expenses (All Time)", f"₹{total_bills:,.2f}")
        with col4:
            st.metric("Net Savings (All Time)", f"₹{net_savings:,.2f}")

# Export to Google Sheets Page
elif page == "📤 Export to Google Sheets":
    st.header("Export Monthly Summary to Google Sheets")
    
    st.info("""
    **Setup Instructions:**
    1. Create a Google Cloud Project and enable Google Sheets API
    2. Create a Service Account and download the JSON credentials file
    3. Create a Google Sheet and share it with the service account email
    4. Get the Sheet ID from the Google Sheet URL
    5. Upload your credentials JSON file below
    """)
    
    with st.expander("📖 Detailed Setup Guide"):
        st.markdown("""
        ### Step 1: Create Google Cloud Project
        1. Go to [Google Cloud Console](https://console.cloud.google.com/)
        2. Create a new project or select an existing one
        3. Enable the **Google Sheets API** and **Google Drive API**
        
        ### Step 2: Create Service Account
        1. Go to **APIs & Services** > **Credentials**
        2. Click **Create Credentials** > **Service Account**
        3. Fill in the details and create
        4. Click on the service account > **Keys** tab
        5. Click **Add Key** > **Create new key** > Choose **JSON**
        6. Download the JSON file (keep it secure!)
        
        ### Step 3: Create and Share Google Sheet
        1. Create a new Google Sheet
        2. Get the Sheet ID from the URL: `https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit`
        3. Share the sheet with the service account email (found in the JSON file as `client_email`)
        4. Give it **Editor** permissions
        
        ### Step 4: Use in this App
        1. Upload your credentials JSON file below
        2. Enter your Google Sheet ID
        3. Select the month to export
        4. Click Export!
        """)
    
    st.divider()
    
    # File upload for credentials
    st.subheader("Step 1: Upload Service Account Credentials")
    credentials_file = st.file_uploader(
        "Upload your Google Service Account JSON file",
        type=['json'],
        help="Upload the JSON credentials file downloaded from Google Cloud Console"
    )
    
    # Store credentials in session state
    if credentials_file is not None:
        # Save uploaded file temporarily
        creds_dir = Path("credentials")
        creds_dir.mkdir(exist_ok=True)
        creds_path = creds_dir / "google_credentials.json"
        
        with open(creds_path, "wb") as f:
            f.write(credentials_file.getbuffer())
        
        st.session_state.google_creds_path = str(creds_path)
        st.success("✅ Credentials file uploaded successfully!")
    elif 'google_creds_path' in st.session_state and Path(st.session_state.google_creds_path).exists():
        st.info(f"✅ Using existing credentials: {st.session_state.google_creds_path}")
    else:
        st.warning("⚠️ Please upload your Google Service Account credentials JSON file")
    
    st.divider()
    
    # Google Sheet ID input
    st.subheader("Step 2: Enter Google Sheet Details")
    sheet_id = st.text_input(
        "Google Sheet ID",
        help="Get this from your Google Sheet URL: https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit",
        placeholder="Enter your Google Sheet ID here"
    )
    
    if sheet_id:
        st.info(f"📊 Sheet URL: https://docs.google.com/spreadsheets/d/{sheet_id}/edit")
    
    st.divider()
    
    # Month selection for export
    st.subheader("Step 3: Select Month to Export")
    col1, col2 = st.columns(2)
    with col1:
        export_year = st.selectbox("Year", range(2020, current_year + 2), index=current_year - 2020)
    with col2:
        export_month = st.selectbox(
            "Month",
            range(1, 13),
            index=current_month - 1,
            format_func=lambda x: datetime(2024, x, 1).strftime("%B")
        )
    
    # Optional worksheet name
    month_name = datetime(export_year, export_month, 1).strftime("%B")
    default_worksheet = f"{export_year}-{month_name}"
    worksheet_name = st.text_input(
        "Worksheet Name (Optional)",
        value=default_worksheet,
        help="Name of the worksheet tab in Google Sheets. Default: YYYY-MonthName"
    )
    
    st.divider()
    
    # Export button
    st.subheader("Step 4: Export to Google Sheets")
    
    if st.button("📤 Export Monthly Summary", type="primary", use_container_width=True):
        # Validate inputs
        if 'google_creds_path' not in st.session_state or not Path(st.session_state.google_creds_path).exists():
            st.error("❌ Please upload your Google Service Account credentials file first!")
        elif not sheet_id:
            st.error("❌ Please enter your Google Sheet ID!")
        else:
            try:
                with st.spinner("Exporting data to Google Sheets..."):
                    # Get monthly summary
                    summary = data_utils.get_monthly_summary(export_year, export_month)
                    prev_summary = data_utils.get_previous_month_summary(export_year, export_month)
                    
                    # Add previous month data for comparison
                    summary['prev_income'] = prev_summary['total_income']
                    summary['prev_investments'] = prev_summary['total_investments']
                    summary['prev_bills'] = prev_summary['total_bills']
                    summary['prev_savings'] = prev_summary['savings']
                    
                    # Export to Google Sheets
                    sheets_export.export_monthly_summary_to_sheets(
                        summary,
                        export_year,
                        export_month,
                        sheet_id,
                        st.session_state.google_creds_path,
                        worksheet_name if worksheet_name else None
                    )
                    
                    st.success(f"✅ Successfully exported {month_name} {export_year} summary to Google Sheets!")
                    st.info(f"📊 Open your sheet: https://docs.google.com/spreadsheets/d/{sheet_id}/edit")
                    
            except Exception as e:
                st.error(f"❌ Export failed: {str(e)}")
                st.info("""
                **Troubleshooting:**
                - Make sure the Google Sheet is shared with the service account email
                - Verify the Sheet ID is correct
                - Check that Google Sheets API is enabled in your Google Cloud project
                - Ensure the credentials JSON file is valid
                """)

# Footer
st.divider()
st.markdown(
    "<div style='text-align: center; color: #666; padding: 1rem;'>"
    "Built with ❤️ using Streamlit | All data stored locally | 100% Free"
    "</div>",
    unsafe_allow_html=True
)

