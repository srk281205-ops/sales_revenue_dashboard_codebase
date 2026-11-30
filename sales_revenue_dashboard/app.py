import os
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text

st.set_page_config(page_title="Sales & Revenue Analysis", page_icon="📊", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#F4F7FB}
[data-testid="stSidebar"]{background:#14213D}
[data-testid="stSidebar"] *{color:#F5F7FA}
.hero{background:linear-gradient(110deg,#14213D,#203D62);padding:22px;border-radius:15px;color:white;margin-bottom:15px}
.hero h1{color:white;margin:0}.hero p{color:#D7E2F0;margin:5px 0 0}
div[data-testid="stMetric"]{background:white;border:1px solid #E7ECF3;padding:14px;border-radius:12px}
</style>
""",unsafe_allow_html=True)

ALIASES={
"order_id":["order id","order_id","order number","transaction id"],
"order_date":["order date","order_date","date","sales date"],
"product":["product","product name","item"],
"category":["category","product category"],"region":["region","sales region"],
"city":["city","location"],"quantity":["quantity","qty","units"],
"unit_price":["unit price","unit_price","price"],"revenue":["revenue","sales","sales amount","total sales","amount"],
"cost":["cost","total cost","cogs"],"profit":["profit","gross profit","net profit"],
"payment_mode":["payment mode","payment method","payment_mode"],"customer":["customer","customer name"]}
def key(x): return " ".join(str(x).strip().lower().replace("_"," ").replace("-"," ").split())
def prepare(frame):
    if frame is None or frame.empty: raise ValueError("Dataset is empty.")
    d=frame.copy(); lookup={key(c):c for c in d.columns}; rename={}
    for canonical, variants in ALIASES.items():
        for v in variants:
            if key(v) in lookup: rename[lookup[key(v)]]=canonical; break
    d=d.rename(columns=rename)
    if "order_date" not in d or "product" not in d: raise ValueError("Required columns: Order Date and Product.")
    if "order_id" not in d: d["order_id"]=[f"ROW-{i+1}" for i in range(len(d))]
    if "quantity" not in d: d["quantity"]=1
    if "revenue" not in d:
        if "unit_price" not in d: raise ValueError("Provide Revenue/Sales or Unit Price.")
        d["revenue"]=pd.to_numeric(d["quantity"],errors="coerce")*pd.to_numeric(d["unit_price"],errors="coerce")
    if "cost" not in d: d["cost"]=0
    for c,default in [("profit",None),("category","Uncategorized"),("region","Unknown"),("city","Unknown"),("payment_mode","Unknown"),("customer","Unknown")]:
        if c not in d: d[c]=d["revenue"]-d["cost"] if c=="profit" else default
        if c in ["category","region","city","payment_mode","customer"]: d[c]=d[c].fillna(default).astype(str)
    d["order_date"]=pd.to_datetime(d["order_date"],errors="coerce")
    for c in ["quantity","unit_price","revenue","cost","profit"]:
        if c in d: d[c]=pd.to_numeric(d[c],errors="coerce")
    d=d.dropna(subset=["order_date","revenue"])
    d["profit"]=d["profit"].fillna(d["revenue"]-d["cost"])
    d["year_month"]=d["order_date"].dt.to_period("M").astype(str)
    if d.empty: raise ValueError("No valid date/revenue rows found.")
    return d
def load_db(url,table):
    if not table.replace("_","").isalnum(): raise ValueError("Table name must contain only letters, numbers and underscores.")
    engine=create_engine(url,pool_pre_ping=True)
    try:
        with engine.connect() as con: return pd.read_sql(text(f'SELECT * FROM "{table}"'),con)
    finally: engine.dispose()
def main():
    st.markdown('<div class="hero"><h1>📊 SALES &amp; REVENUE ANALYSIS</h1><p>Performance overview · Interactive retail analytics</p></div>',unsafe_allow_html=True)
    with st.sidebar:
        st.header("Data source")
        source=st.radio("Load from",["Sample dataset","Upload CSV / Excel","Connect SQL database"])
        raw=None
        if source=="Sample dataset":
            raw=pd.read_csv(Path(__file__).parent/"data"/"sample_sales.csv")
            st.caption("Built-in 1,200-row sample")
        elif source=="Upload CSV / Excel":
            file=st.file_uploader("Choose file",type=["csv","xlsx","xls"])
            if file:
                raw=pd.read_csv(file) if file.name.lower().endswith(".csv") else pd.read_excel(file)
        else:
            url=st.text_input("SQLAlchemy DATABASE_URL",value=os.getenv("DATABASE_URL",""),type="password")
            table=st.text_input("Table name",value=os.getenv("SALES_TABLE","sales"))
            if st.button("Load database"):
                try: st.session_state["db_data"]=load_db(url,table); st.success("Loaded database table.")
                except Exception as e: st.error(f"Database error: {e}")
            raw=st.session_state.get("db_data")
    if raw is None: st.info("Choose a data source in the sidebar."); st.stop()
    try: data=prepare(raw)
    except Exception as e: st.error(str(e)); st.stop()
    with st.sidebar:
        st.header("Interactive filters")
        lo,hi=data.order_date.min().date(),data.order_date.max().date()
        dr=st.date_input("Order date range",(lo,hi),min_value=lo,max_value=hi)
        region=st.multiselect("Region",sorted(data.region.unique()),default=sorted(data.region.unique()))
        category=st.multiselect("Category",sorted(data.category.unique()),default=sorted(data.category.unique()))
        payment=st.multiselect("Payment mode",sorted(data.payment_mode.unique()),default=sorted(data.payment_mode.unique()))
    if isinstance(dr,(tuple,list)) and len(dr)==2: start,end=map(pd.Timestamp,dr)
    else: start=end=pd.Timestamp(dr)
    d=data[data.order_date.between(start,end)&data.region.isin(region)&data.category.isin(category)&data.payment_mode.isin(payment)]
    if d.empty: st.warning("No rows match the selected filters."); st.stop()
    revenue=float(d.revenue.sum()); profit=float(d.profit.sum()); orders=d.order_id.nunique()
    quantity=float(d.quantity.sum()); aov=revenue/orders if orders else 0; margin=profit/revenue if revenue else 0
    st.subheader("Business performance")
    cols=st.columns(6)
    for col,label,value in zip(cols,["Total Revenue","Total Profit","Total Orders","Total Quantity","Average Order Value","Profit Margin"],
        [f"₹{revenue:,.0f}",f"₹{profit:,.0f}",f"{orders:,}",f"{quantity:,.0f}",f"₹{aov:,.0f}",f"{margin:.1%}"]):
        col.metric(label,value)
    a,b=st.columns([1.6,1])
    with a:
        st.subheader("Monthly revenue trend")
        trend=d.groupby("year_month",as_index=False).revenue.sum().sort_values("year_month")
        fig=px.line(trend,x="year_month",y="revenue",markers=True,color_discrete_sequence=["#16A6A1"],labels={"year_month":"Month","revenue":"Revenue"})
        fig.update_layout(height=350,margin=dict(l=10,r=10,t=20,b=10),plot_bgcolor="white",paper_bgcolor="white")
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.subheader("Revenue by category")
        cat=d.groupby("category",as_index=False).revenue.sum()
        fig=px.pie(cat,names="category",values="revenue",hole=.6,color_discrete_sequence=px.colors.qualitative.Bold)
        fig.update_layout(height=350,margin=dict(l=10,r=10,t=20,b=10))
        st.plotly_chart(fig,use_container_width=True)
    a,b=st.columns([1.25,1])
    with a:
        st.subheader("Top 10 products by revenue")
        top=d.groupby("product",as_index=False).revenue.sum().nlargest(10,"revenue").sort_values("revenue")
        fig=px.bar(top,x="revenue",y="product",orientation="h",color="revenue",color_continuous_scale=["#B9E7E4","#16A6A1"],labels={"revenue":"Revenue","product":"Product"})
        fig.update_layout(height=390,margin=dict(l=10,r=20,t=20,b=10),coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.subheader("Profit by region")
        reg=d.groupby("region",as_index=False).profit.sum()
        fig=px.bar(reg,x="region",y="profit",color="profit",color_continuous_scale=["#B9E7E4","#16A6A1"],labels={"profit":"Profit","region":"Region"})
        fig.update_layout(height=390,margin=dict(l=10,r=10,t=20,b=10),coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)
    a,b=st.columns(2)
    with a:
        st.subheader("Revenue by city")
        city=d.groupby("city",as_index=False).revenue.sum().nlargest(12,"revenue")
        st.plotly_chart(px.bar(city,x="revenue",y="city",orientation="h",labels={"revenue":"Revenue","city":"City"}),use_container_width=True)
    with b:
        st.subheader("Sales by payment mode")
        pay=d.groupby("payment_mode",as_index=False).revenue.sum()
        st.plotly_chart(px.bar(pay,x="payment_mode",y="revenue",labels={"payment_mode":"Payment mode","revenue":"Revenue"}),use_container_width=True)
    with st.expander("View and export filtered sales records"):
        st.dataframe(d,use_container_width=True,hide_index=True)
        st.download_button("Download filtered CSV",d.to_csv(index=False).encode(), "filtered_sales.csv","text/csv")
    st.caption("Currency: Indian Rupees (₹) · All charts and KPI cards respond to the sidebar filters.")
if __name__=="__main__": main()
