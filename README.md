# Papertrail | Interactive sales analytics
[Open dashboard](https://ayogitha10-sys.github.io/papertrail-sales/) · [Sample CSV](docs/template.csv)

![Dashboard](dashboard.png)

## Enter and manage sales
Choose **Add sale**. The first entry starts a clean workspace by default. Uncheck the box to extend the demo instead. Reuse the same order ID, date, customer and status for multiple products on one receipt.

**Manage sales** searches every month including cancelled orders. Edit one product line or confirm deletion. Changes to customer, date and payment status apply to all lines with the same order ID. Changing an ID moves that line. After a change, the dashboard opens the all-month product report.

**Save all as CSV** exports the seven supported fields for every sale, including cancelled lines. Reopen it with **Upload CSV**. Refresh clears edits. Upload replaces the dataset. Report exports only include the selected results. Demo dates use the first of each month.

## Reports
Select a month, switch between units and revenue, explore five reports or search and export the matching rows. The chart displays up to 20 products and the table previews 200 rows. All matched rows export. SQL and a practice quiz are below the reports.

Upload a UTF-8 CSV with one product per order line. Use the template headers. Use distinct customer labels, numeric order IDs, YYYY-MM-DD dates, integer quantities and INR unit prices. Status accepts Paid or Cancelled and defaults to Paid when omitted. Maximum 2 MB and 10,000 lines. Use anonymised data. Files are processed in browser memory and cleared on refresh.

The public version runs docs/engine.py and SQLite via Pyodide 0.27.7 (bundled in docs/runtime with license files). The first visit downloads the Python runtime. JavaScript connects the controls to Python. SQL aggregates integer paise. Serve locally with python -m http.server 8000 --directory docs then visit http://localhost:8000.

## Original Streamlit learning version
The guide and Start.cmd cover the smaller sample-only version.

Extract the folder. In a terminal here run:
```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Stop with Ctrl+C. Run the eight checks with python -m unittest -v.
The database resets on every interaction. All sample periods have paid sales.
Prices are whole rupees. Revenue excludes cancellations and does not model returns, taxes or costs.

Start with practice.py, then read shop.sql, shop.py and app.py.
Customers -> orders -> order_items <- products. One receipt can include many lines.
Choose Jan and Customers to find three people without paid orders. Switch to All months
to see only Leela with zero. Open the SQL panel to compare the queries.
