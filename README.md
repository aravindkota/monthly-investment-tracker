# Monthly Investment & Budget Tracker

A local, cost-effective Python application to track your monthly budget, income, investments, and bills.

## Features

- 📊 Interactive dashboard built with Streamlit
- 💰 Track monthly income
- 📈 Monitor investments (Mutual Funds, Stocks, ETFs, Bank Deposits - Indian schemes)
- 💳 Track monthly bills and expenses
- 📉 Visual insights and analytics
- 💾 Local data storage (CSV files)
- 📤 Export to Excel, PDF, or Google Sheets
- ✏️ Edit and delete entries
- 📊 Month-over-month comparisons
- 🆓 100% free and runs locally

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the dashboard:
```bash
streamlit run app.py
```

The dashboard will open in your default web browser at `http://localhost:8501`

## Data Storage

All data is stored locally in CSV files in the `data/` directory:
- `income.csv` - Monthly income records
- `investments.csv` - Investment records
- `bills.csv` - Monthly bills and expenses

## Tech Stack

- **Streamlit**: Free, open-source dashboard framework
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualizations
- **CSV**: Simple, local data storage
- **OpenPyXL**: Excel file generation
- **ReportLab**: PDF file generation
- **Google Sheets API**: Optional export functionality (free tier available)

All tools are free, open-source, and run entirely locally on your machine.

## Export Options

The application supports multiple export formats:

### Excel Export
- Click "📊 Download as Excel" button on the Dashboard
- Generates a formatted Excel file with all monthly data
- Includes summary, income, investments, and bills details
- Auto-formatted with colors and borders

### PDF Export
- Click "📄 Download as PDF" button on the Dashboard
- Generates a professional PDF report
- Perfect for printing or sharing
- Includes all monthly summary data

### Google Sheets Export
- Go to "📤 Export to Google Sheets" page
- Follow setup instructions
- Automatically syncs monthly summaries to Google Sheets
- Creates separate worksheets for each month

## Google Sheets Export

The application supports exporting monthly summaries to Google Sheets:

1. Go to **"📤 Export to Google Sheets"** page
2. Follow the setup instructions to:
   - Create a Google Cloud project
   - Enable Google Sheets API
   - Create a service account and download credentials
   - Create and share a Google Sheet
3. Upload your credentials and enter your Sheet ID
4. Select the month and export!

**Note:** Google Sheets API has a free tier with generous limits. The credentials file is stored locally and never uploaded to any server.

