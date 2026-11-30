# Sales & Revenue Analysis Dashboard

Deployable Streamlit dashboard built for the supplied Sales & Revenue Analysis brief.

## Features
- Import Excel (`.xlsx`, `.xls`) and CSV files.
- Load a SQL table through a SQLAlchemy `DATABASE_URL` (PostgreSQL and SQLite supported; install the matching DB driver for other databases).
- Sample retail dataset with 1,200 rows.
- KPI cards: Total Revenue, Total Profit, Total Orders, Total Quantity, Average Order Value, Profit Margin.
- Monthly revenue trend, top 10 products, revenue by category, profit by region, revenue by city, payment mode chart.
- Interactive date, region, category, and payment-mode filters.
- Filtered records preview and CSV export.
- Case-insensitive matching for common column names.

## Run locally
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Open http://localhost:8501.

## Database mode
Set `DATABASE_URL` and `SALES_TABLE` in your environment. Example PowerShell:

```powershell
$env:DATABASE_URL="postgresql+psycopg2://user:password@localhost:5432/salesdb"
$env:SALES_TABLE="sales"
streamlit run app.py
```

The table name may contain only letters, numbers and underscores. Required source fields: `Order Date`, `Product`, and either `Revenue`/`Sales` or `Unit Price`. Optional fields are filled with safe defaults.

## Docker deployment

```bash
docker build -t sales-revenue-dashboard .
docker run --rm -p 8501:8501 sales-revenue-dashboard
```

Visit http://localhost:8501.

## Streamlit Community Cloud
Push this folder to GitHub, create a Streamlit Community Cloud app, select `app.py` as the entry point, and deploy. Add database credentials as secrets/environment variables; never commit credentials.

## Tests
```bash
pytest -q
```

## Structure
```text
sales_revenue_dashboard/
├── app.py
├── requirements.txt
├── Dockerfile
├── README.md
├── data/sample_sales.csv
├── data/sample_sales.xlsx
└── tests/test_data_processing.py
```

This is a deployable web dashboard implementation of the project statement, not a Power BI `.pbix` file.
