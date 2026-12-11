from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
REPORTS = ROOT / "reports"
sns.set_theme(style="whitegrid")

def load_data():
    path = DATA / "cleaned_online_retail.csv"
    if not path.exists():
        path = DATA / "online_retail.csv"
    if not path.exists():
        path = DATA / "data.csv"
    if not path.exists():
        raise FileNotFoundError(
            "Put cleaned_online_retail.csv, online_retail.csv, or data.csv in the data folder."
        )
    try:
        df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="cp1252", low_memory=False)
    df.columns = df.columns.str.strip()
    required = [
        "InvoiceNo", "StockCode", "Description", "InvoiceDate",
        "Quantity", "UnitPrice", "Country",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    for c in ["InvoiceNo", "StockCode", "Country"]:
        df[c] = df[c].astype("string").str.strip()
    df["Description"] = df["Description"].astype("string").str.strip().fillna("Unknown")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
    if "CustomerID" not in df:
        df["CustomerID"] = np.nan
    df["CustomerID"] = pd.to_numeric(df["CustomerID"], errors="coerce")
    df = df.dropna(subset=["InvoiceNo", "InvoiceDate", "Quantity", "UnitPrice"]).copy()
    df["IsCancelled"] = df["InvoiceNo"].astype("string").str.startswith("C", na=False)
    df["LineAmount"] = df["Quantity"] * df["UnitPrice"]
    df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["Weekday"] = df["InvoiceDate"].dt.day_name()
    return df, path.name

def save_chart(name):
    plt.tight_layout()
    plt.savefig(CHARTS / name, dpi=160, bbox_inches="tight")
    plt.close()

def main():
    CHARTS.mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    df, source = load_data()
    sales = df[(~df["IsCancelled"]) & (df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
    sales["Revenue"] = sales["Quantity"] * sales["UnitPrice"]
    returns = df[(df["Quantity"] < 0) | df["IsCancelled"]].copy()
    returns["AbsAmount"] = (returns["Quantity"] * returns["UnitPrice"]).abs()
    if sales.empty:
        raise ValueError("No positive non-cancelled sales records found.")

    insights = []

    # 1 Monthly revenue
    monthly = sales.groupby("Month")["Revenue"].sum().sort_index()
    plt.figure(figsize=(11,5)); sns.lineplot(x=monthly.index, y=monthly.values, marker="o")
    plt.title("1. Monthly Revenue Trend"); plt.xlabel("Month"); plt.ylabel("Revenue")
    plt.xticks(rotation=45); save_chart("01_monthly_revenue.png")
    peak, low = monthly.idxmax(), monthly.idxmin()
    insights.append(f"Monthly revenue peaked in {peak} ({monthly.max():,.2f}) and was lowest in {low} ({monthly.min():,.2f}). Investigate seasonal demand and plan inventory and campaigns accordingly.")
    monthly.rename("Revenue").to_csv(REPORTS/"monthly_revenue.csv")

    # 2 Top products
    prod = sales.groupby("Description", dropna=False)["Quantity"].sum().nlargest(10).sort_values()
    plt.figure(figsize=(11,6)); sns.barplot(x=prod.values, y=prod.index.astype(str))
    plt.title("2. Top 10 Best-Selling Products"); plt.xlabel("Units sold"); plt.ylabel("Product")
    save_chart("02_top_products.png")
    insights.append(f"The highest-volume product is {str(prod.idxmax())} ({prod.max():,.0f} units). Check its stock availability and profit margin before prioritizing it.")
    prod.rename("UnitsSold").to_csv(REPORTS/"top_products.csv")

    # 3 Country revenue
    country = sales.groupby("Country")["Revenue"].sum().nlargest(10).sort_values()
    plt.figure(figsize=(11,6)); sns.barplot(x=country.values, y=country.index)
    plt.title("3. Top 10 Countries by Revenue"); plt.xlabel("Revenue"); plt.ylabel("Country")
    save_chart("03_country_revenue.png")
    insights.append(f"{country.idxmax()} generated the highest revenue ({country.max():,.2f}) among the countries in the dataset. Compare customer counts, order values and delivery costs before expanding a market.")
    country.rename("Revenue").to_csv(REPORTS/"country_revenue.csv")

    # 4 Customer order frequency
    cust_orders = sales.dropna(subset=["CustomerID"]).groupby("CustomerID")["InvoiceNo"].nunique()
    plt.figure(figsize=(10,5)); sns.histplot(x=cust_orders.to_numpy(), bins=30, kde=True)
    plt.title("4. Distribution of Orders per Customer"); plt.xlabel("Distinct orders"); plt.ylabel("Number of customers")
    save_chart("04_customer_distribution.png")
    repeat = (cust_orders >= 2).mean()*100 if len(cust_orders) else 0
    insights.append(f"The median identified customer placed {cust_orders.median():.0f} order(s); {repeat:.1f}% placed at least two orders. This helps assess repeat purchasing and retention opportunities.")
    cust_orders.rename("NumberOfOrders").to_csv(REPORTS/"customer_order_frequency.csv")

    # 5 Weekday revenue
    day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    weekday = sales.groupby("Weekday")["Revenue"].sum().reindex(day_order).dropna()
    plt.figure(figsize=(10,5)); sns.barplot(x=weekday.index, y=weekday.values)
    plt.title("5. Revenue by Day of Week"); plt.xlabel("Day"); plt.ylabel("Revenue")
    plt.xticks(rotation=25); save_chart("05_weekday_sales.png")
    insights.append(f"{weekday.idxmax()} had the highest recorded revenue ({weekday.max():,.2f}). Consider this pattern when planning promotions and staffing, while also checking transaction volumes.")
    weekday.rename("Revenue").to_csv(REPORTS/"weekday_revenue.csv")

    # 6 Order value boxplot
    orders = sales.groupby("InvoiceNo")["Revenue"].sum()
    plt.figure(figsize=(10,4)); sns.boxplot(x=orders.values)
    plt.title("6. Order Value Distribution"); plt.xlabel("Order value")
    save_chart("06_order_value.png")
    insights.append(f"Median order value was {orders.median():,.2f}, compared with a mean of {orders.mean():,.2f}. A higher mean may indicate a small number of unusually large orders.")
    orders.rename("OrderValue").to_csv(REPORTS/"order_values.csv")

    # 7 Sales vs returns/cancellations
    amounts = [sales["Revenue"].sum(), returns["AbsAmount"].sum()]
    labels = ["Positive non-cancelled sales", "Return/cancellation flagged activity"]
    plt.figure(figsize=(10,5)); sns.barplot(x=labels, y=amounts)
    plt.title("7. Sales vs Return/Cancellation Activity"); plt.ylabel("Amount (absolute value)")
    plt.xticks(rotation=10); save_chart("07_returns_analysis.png")
    ratio = amounts[1]/amounts[0]*100 if amounts[0] else 0
    insights.append(f"Return/cancellation-flagged activity equals {ratio:.2f}% of positive sales by absolute line amount. This is an exploratory indicator, not an accounting return rate, because cancellation and negative-quantity records can overlap.")
    pd.DataFrame({"Activity":labels,"Amount":amounts}).to_csv(REPORTS/"sales_vs_returns.csv",index=False)

    # 8 Customer revenue vs frequency
    customer = sales.dropna(subset=["CustomerID"]).groupby("CustomerID").agg(
        Orders=("InvoiceNo","nunique"), Revenue=("Revenue","sum")).reset_index()
    plt.figure(figsize=(10,6)); sns.scatterplot(data=customer,x="Orders",y="Revenue",alpha=.6)
    plt.title("8. Customer Order Frequency vs Revenue"); plt.xlabel("Distinct orders"); plt.ylabel("Customer revenue")
    save_chart("08_customer_revenue.png")
    corr = customer[["Orders","Revenue"]].corr().iloc[0,1] if len(customer)>1 else float("nan")
    top = customer.nlargest(1, "Revenue").iloc[0] if not customer.empty else None
    top_msg = f"Customer {top['CustomerID']:.0f} has the highest revenue ({top['Revenue']:,.2f}). " if top is not None else "No identified customers were available. "
    insights.append(top_msg + (f"Order frequency and revenue correlation is {corr:.2f}. " if pd.notna(corr) else "") + "Use this chart to identify valuable customers; correlation does not prove causation.")
    customer.to_csv(REPORTS/"customer_revenue.csv",index=False)

    # Report files
    titles = ["Monthly Revenue Trend","Top Products","Revenue by Country","Customer Order Frequency",
              "Revenue by Weekday","Order Value Distribution","Sales vs Returns","Customer Revenue"]
    lines = ["# E-commerce EDA Business Insights","",f"**Input:** {source}",f"**Rows loaded:** {len(df):,}",
             f"**Positive sales rows:** {len(sales):,}",f"**Return/cancellation flagged rows:** {len(returns):,}",""]
    chart_names = ["01_monthly_revenue","02_top_products","03_country_revenue","04_customer_distribution",
                   "05_weekday_sales","06_order_value","07_returns_analysis","08_customer_revenue"]
    for i,(title,insight,chart) in enumerate(zip(titles,insights,chart_names),1):
        lines += [f"## {i}. {title}",insight,f"![{title}](../charts/{chart}.png)",""]
    lines += ["## Methodology and limitations",
      "- Revenue charts use positive quantities, positive unit prices, and invoices not marked as cancellations.",
      "- Negative quantities and cancellation invoices are analyzed separately.",
      "- Rows without CustomerID are excluded from customer-level charts, but remain in overall sales analysis.",
      "- Return/cancellation activity is exploratory and is not an accounting reconciliation.",
      "- Findings describe the supplied dataset; they do not prove the cause of observed patterns."]
    report = "\n".join(lines)
    (REPORTS/"eda_business_insights.md").write_text(report,encoding="utf-8")

    # PDF report, including charts and data-driven insights
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="InsightText",parent=styles["BodyText"],fontSize=9,leading=13,spaceAfter=9))
    story=[Paragraph("E-commerce Exploratory Data Analysis",styles["Title"]),
           Paragraph(f"Input dataset: {source}",styles["Normal"]),Spacer(1,10),
           Paragraph(f"Rows analyzed: {len(df):,} | Positive sales rows: {len(sales):,} | Return/cancellation flagged rows: {len(returns):,}",styles["Normal"]),
           Spacer(1,14),Paragraph("Business Insights",styles["Heading1"])]
    for i,(title,insight) in enumerate(zip(titles,insights),1):
        story.append(Paragraph(f"<b>{i}. {title}</b><br/>{insight}",styles["InsightText"]))
    story.append(PageBreak()); story.append(Paragraph("Eight Visualizations",styles["Heading1"]))
    for title,chart in zip(titles,chart_names):
        story += [Paragraph(title,styles["Heading2"]),Image(str(CHARTS/f"{chart}.png"),width=16*cm,height=8.2*cm),Spacer(1,8)]
    SimpleDocTemplate(str(REPORTS/"eda_business_insights.pdf"),pagesize=A4,
        rightMargin=1.4*cm,leftMargin=1.4*cm,topMargin=1.4*cm,bottomMargin=1.4*cm).build(story)

    print("\nEDA COMPLETED")
    print("Input file:",source)
    print("Rows loaded:",len(df),"| Positive sales:",len(sales),"| Returns/cancellations:",len(returns))
    print("Eight charts saved to:",CHARTS)
    print("Reports saved to:",REPORTS)
    for i,(title,insight) in enumerate(zip(titles,insights),1):
        print(f"\n{i}. {title}\n{insight}")

if __name__ == "__main__":
    main()
