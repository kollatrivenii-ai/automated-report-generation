"""
Automated Report Generation
---------------------------
Reads a CSV file, analyses it with pandas, builds charts with matplotlib
and writes a formatted PDF report with reportlab.

Usage:
    python report_generator.py                       # uses sales_data.csv
    python report_generator.py --input mydata.csv --output my_report.pdf
"""
import argparse
import os
from datetime import datetime

import matplotlib
matplotlib.use("Agg")  # no GUI needed
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)


# ---------- 1. LOAD DATA ----------
def load_data(path):
    df = pd.read_csv(path, parse_dates=["Date"])
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    return df


# ---------- 2. ANALYSE ----------
def analyse(df):
    return {
        "total_revenue": df["Revenue"].sum(),
        "total_units": df["Units"].sum(),
        "avg_order": df["Revenue"].mean(),
        "top_region": df.groupby("Region")["Revenue"].sum().idxmax(),
        "top_product": df.groupby("Product")["Revenue"].sum().idxmax(),
        "by_region": df.groupby("Region")["Revenue"].sum().sort_values(ascending=False),
        "by_product": df.groupby("Product")["Revenue"].sum().sort_values(ascending=False),
        "by_month": df.groupby("Month")["Revenue"].sum(),
    }


# ---------- 3. CHARTS ----------
def make_charts(stats, folder="charts"):
    os.makedirs(folder, exist_ok=True)
    paths = {}

    ax = stats["by_region"].plot(kind="bar", color="#2E75B6", figsize=(6, 3.5))
    ax.set_title("Revenue by Region"); ax.set_ylabel("Revenue")
    plt.xticks(rotation=0); plt.tight_layout()
    paths["region"] = f"{folder}/region.png"
    plt.savefig(paths["region"], dpi=150); plt.close()

    ax = stats["by_month"].plot(kind="line", marker="o", color="#C55A11", figsize=(6, 3.5))
    ax.set_title("Monthly Revenue Trend"); ax.set_ylabel("Revenue")
    plt.tight_layout()
    paths["month"] = f"{folder}/month.png"
    plt.savefig(paths["month"], dpi=150); plt.close()

    stats["by_product"].plot(kind="pie", autopct="%1.1f%%", figsize=(4.5, 4.5))
    plt.title("Revenue Share by Product"); plt.ylabel("")
    plt.tight_layout()
    paths["product"] = f"{folder}/product.png"
    plt.savefig(paths["product"], dpi=150); plt.close()
    return paths


# ---------- 4. BUILD PDF ----------
def build_pdf(df, stats, charts, output):
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(output, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
    s = []

    s.append(Paragraph("Sales Performance Report", styles["Title"]))
    s.append(Paragraph(f"Generated on {datetime.now():%d %B %Y, %H:%M}", styles["Normal"]))
    s.append(Spacer(1, 16))

    s.append(Paragraph("Summary", styles["Heading2"]))
    summary = [
        ["Total Revenue", f"{stats['total_revenue']:,.0f}"],
        ["Total Units Sold", f"{stats['total_units']:,}"],
        ["Average Sale Value", f"{stats['avg_order']:,.2f}"],
        ["Top Region", stats["top_region"]],
        ["Top Product", stats["top_product"]],
    ]
    t = Table(summary, colWidths=[7*cm, 7*cm])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#DDEBF7")),
    ]))
    s += [t, Spacer(1, 16)]

    s.append(Paragraph("Charts", styles["Heading2"]))
    s.append(Image(charts["region"], width=14*cm, height=8*cm))
    s.append(Image(charts["month"], width=14*cm, height=8*cm))
    s.append(Image(charts["product"], width=10*cm, height=10*cm))

    s.append(Paragraph("Detailed Data", styles["Heading2"]))
    rows = [["Date", "Region", "Product", "Units", "Revenue"]]
    for _, r in df.iterrows():
        rows.append([r["Date"].strftime("%Y-%m-%d"), r["Region"], r["Product"],
                     r["Units"], f"{r['Revenue']:,}"])
    dt = Table(rows, repeatRows=1)
    dt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E75B6")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
    ]))
    s.append(dt)

    doc.build(s)


# ---------- MAIN ----------
def main():
    p = argparse.ArgumentParser(description="Automated PDF report generator")
    p.add_argument("--input", default="sales_data.csv")
    p.add_argument("--output", default="sales_report.pdf")
    a = p.parse_args()

    df = load_data(a.input)
    stats = analyse(df)
    charts = make_charts(stats)
    build_pdf(df, stats, charts, a.output)
    print(f"Report created: {a.output}")


if __name__ == "__main__":
    main()
