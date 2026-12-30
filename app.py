from contextlib import closing
import pandas as pd
import streamlit as st
from shop import open_shop, queries

st.set_page_config(page_title="Papertrail | Sales", layout="wide")
st.html("""<style>
.block-container{max-width:1180px;padding-top:4.5rem}
header{background:transparent!important}
.hero{color:white;padding:26px 32px;background:radial-gradient(circle at 92% 150%,#ecb667 0 13%,transparent 13.2%),radial-gradient(circle at 92% 150%,#248777 0 22%,transparent 22.2%),#103d39;border-radius:18px;margin-bottom:10px}
.hero b{font: bold 12px sans-serif;letter-spacing:3px;color:#9ce9cf}
.hero div{font: 42px Georgia;margin:9px 0}
[data-testid=stMetric]{background:#edf6f1;border-radius:14px;padding:14px 20px;color:#103d39}
[data-testid=stMetric] *{color:#103d39!important}</style><div class="hero"><b>PAPERTRAIL &nbsp; / &nbsp; STORE ANALYTICS</b>
<div>Sales overview</div>Fictional stationery shop &nbsp; · &nbsp; Q1 2026 &nbsp; · &nbsp; Paid orders only</div>""")

st.link_button("Open the full dashboard with CSV uploads", "https://ayogitha10-sys.github.io/papertrail-sales/")
left, right = st.columns([3, 2])
period = left.segmented_control("Sales period", ["All months", "Jan", "Feb", "Mar"],
                                default="All months") or "All months"
report = right.selectbox("Explore the data", list(queries))
with closing(open_shop(period)) as db:
    revenue, count, buyers = db.execute(
        "SELECT SUM(total), COUNT(*), COUNT(DISTINCT customer_id) FROM receipts"
    ).fetchone()
    products = pd.read_sql_query(queries["Products"], db)
    data = pd.read_sql_query(queries[report], db)

metrics = {"Revenue": f"₹{revenue:,}", "Paid orders": count,
           "Average order": f"₹{revenue/count:,.2f}", "Buyers": buyers}
for column, (label, value) in zip(st.columns(4), metrics.items()):
    column.metric(label, value)

a, b = st.columns([2, 3], gap="large")
with a:
    st.subheader("Revenue by product")
    for row in products.itertuples():
        st.progress(row.revenue / revenue, text=f"{row.product}  ·  ₹{row.revenue:,}  ·  {row.revenue/revenue:.1%}")
    st.caption("Each bar shows a share of paid revenue.")
with b:
    st.subheader(report)
    st.dataframe(data, hide_index=True, height=230)
    st.download_button("Download table as CSV", data.to_csv(index=False),
                       f"{report}-{period}.csv", "text/csv")
with st.expander("See the SQL behind this table"):
    st.code(queries[report], language="sql")
    st.write("Sales has one row per paid product line. Receipts combines those lines into one row per order. All amounts are in rupees.")
with st.expander("Practice • Can you spot the counting mistake?"):
    st.write("Order 101 has two notebooks and a pen set. How many orders is that?")
    answer = st.radio("Choose a count", [1, 2, 3], index=None, horizontal=True)
    if answer == 1:
        st.success("Exactly. One receipt, two product lines, three units. Revenue = 2 × ₹150 + ₹100 = ₹400.")
    elif answer:
        st.info("Count distinct order IDs. The notebooks and pen set share ID 101. Try again.")


