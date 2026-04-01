# build_excel.py — Creates the full Excel workbook
import pandas as pd
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

df     = pd.read_csv("data/customer_data_clean.csv", parse_dates=["purchase_date"])
df_raw = pd.read_csv("data/customer_data.csv")

# Helper style functions
def hfont(color="FFFFFF"): return Font(name="Arial",bold=True,color=color,size=11)
def cfont():               return Font(name="Arial", size=10)
def hfill(hex): return PatternFill("solid", fgColor=hex)
def bdr():
    s = Side(style="thin", color="D0D5DD")
    return Border(left=s, right=s, top=s, bottom=s)

wb = Workbook()

# ── Sheet 1: Raw Data ──────────────────────────────────────────
ws1 = wb.active
ws1.title = "Raw Data"
headers = list(df_raw.columns)
ws1.append(headers)
for cell in ws1[1]:
    cell.font = hfont()
    cell.fill = hfill("1E2D3D")
    cell.alignment = Alignment(horizontal="center", vertical="center")
for row in df_raw.itertuples(index=False):
    ws1.append(list(row))
for i in range(1, len(headers)+1):
    ws1.column_dimensions[get_column_letter(i)].width = 20
ws1.freeze_panes = "A2"

# ── Sheet 2: Clean Data ───────────────────────────────────────
ws2 = wb.create_sheet("Clean Data")
clean_cols = ["customer_id","age","gender","region","customer_segment",
              "acquisition_channel","purchase_date","product_purchased",
              "quantity","unit_price","total_spend","num_site_visits",
              "avg_session_minutes","email_open_rate","satisfaction_score","churned"]
df_c = df[clean_cols].copy()
df_c["purchase_date"] = df_c["purchase_date"].dt.strftime("%Y-%m-%d")
ws2.append(list(df_c.columns))
for cell in ws2[1]:
    cell.font = hfont()
    cell.fill = hfill("1A6FBF")
    cell.alignment = Alignment(horizontal="center")
for row in df_c.itertuples(index=False):
    ws2.append(list(row))
for i in range(1, len(df_c.columns)+1):
    ws2.column_dimensions[get_column_letter(i)].width = 20
ws2.freeze_panes = "A2"
# ── Sheet 3: Summary Stats ────────────────────────────────────
ws3 = wb.create_sheet("Summary Stats")
ws3.column_dimensions["A"].width = 30
ws3.column_dimensions["B"].width = 22

# Overall KPIs
ws3["A1"] = "Overall KPIs"
ws3["A1"].font = hfont("FFFFFF")
ws3["A1"].fill = hfill("1A6FBF")
kpis = [
    ("Total Customers",         f"{len(df):,}"),
    ("Total Revenue",           f"${df['total_spend'].sum():,.2f}"),
    ("Average Spend",           f"${df['total_spend'].mean():,.2f}"),
    ("Churn Rate",              f"{df['churned'].mean()*100:.1f}%"),
    ("Avg Satisfaction Score",  f"{df['satisfaction_score'].mean():.2f} / 5"),
]
for i, (k, v) in enumerate(kpis, 2):
    ws3[f"A{i}"] = k
    ws3[f"B{i}"] = v
    ws3[f"A{i}"].font = cfont()
    ws3[f"B{i}"].font = Font(name="Arial", size=10, bold=True)

# Segment breakdown
ws3["A8"] = "Segment Summary"
ws3["A8"].font = hfont("FFFFFF")
ws3["A8"].fill = hfill("0D7A5C")
seg = df.groupby("customer_segment").agg(
    customers=("customer_id","count"), revenue=("total_spend","sum"),
    avg_spend=("total_spend","mean"),  churn=("churned","mean")
).round(2).reindex(["Premium","Standard","Basic"])
ws3["A9"] = "Segment"; ws3["B9"] = "Customers"
ws3["C9"] = "Revenue"; ws3["D9"] = "Avg Spend"; ws3["E9"] = "Churn %"
for cell in [ws3["A9"],ws3["B9"],ws3["C9"],ws3["D9"],ws3["E9"]]:
    cell.font = hfont("FFFFFF"); cell.fill = hfill("0D7A5C")
ws3.column_dimensions["C"].width = 16
ws3.column_dimensions["D"].width = 16
ws3.column_dimensions["E"].width = 12
for i, (seg_name, row) in enumerate(seg.iterrows(), 10):
    ws3[f"A{i}"] = seg_name
    ws3[f"B{i}"] = int(row["customers"])
    ws3[f"C{i}"] = f"${row['revenue']:,.2f}"
    ws3[f"D{i}"] = f"${row['avg_spend']:,.2f}"
    ws3[f"E{i}"] = f"{row['churn']*100:.1f}%"
# ── Sheet 4: Pivot Analysis ───────────────────────────────────
ws4 = wb.create_sheet("Pivot Analysis")
ws4["A1"] = "Monthly Revenue 2024"
ws4["A1"].font = hfont("FFFFFF")
ws4["A1"].fill = hfill("1A6FBF")
monthly = df.groupby("month")["total_spend"].sum().reset_index()
months  = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
ws4["A2"] = "Month"; ws4["B2"] = "Revenue ($)"
for i, row in monthly.iterrows():
    ws4[f"A{i+3}"] = months[int(row["month"])-1]
    ws4[f"B{i+3}"] = round(row["total_spend"], 2)
ws4[f"A16"] = "TOTAL"
ws4[f"B16"] = f"=SUM(B3:B15)"
ws4.column_dimensions["A"].width = 14
ws4.column_dimensions["B"].width = 18

# ── Sheet 5: Insights ─────────────────────────────────────────
ws5 = wb.create_sheet("Insights & Recs")
ws5.column_dimensions["A"].width = 35
ws5.column_dimensions["B"].width = 60
ws5["A1"] = "Insight"
ws5["B1"] = "Business Recommendation"
ws5["A1"].font = hfont(); ws5["A1"].fill = hfill("1E2D3D")
ws5["B1"].font = hfont(); ws5["B1"].fill = hfill("1E2D3D")
insights = [
  ("Premium = 42% revenue from 22% of customers",
   "Launch loyalty programme. Target Standard→Premium upgrades. Est: +$12K ARR"),
  ("Basic churn at 40% — 5x higher than Premium",
   "30-day onboarding email sequence + 14-day inactivity win-back trigger"),
  ("Referral = best LTV. Paid Ads = highest churn",
   "Shift 20% of Paid Ads budget to referral incentive programme"),
  ("Q4 revenue 66% above Q1 — seasonal risk",
   "Q1 promotional campaign: January renewal offers, February bundles"),
  ("Satisfaction score predicts churn (r = -0.17)",
   "48h post-purchase survey. Auto-flag scores <= 2 for CS follow-up"),
]
for i, (ins, rec) in enumerate(insights, 2):
    ws5[f"A{i}"] = ins
    ws5[f"B{i}"] = rec
    ws5[f"A{i}"].alignment = Alignment(wrap_text=True, vertical="top")
    ws5[f"B{i}"].alignment = Alignment(wrap_text=True, vertical="top")
    ws5.row_dimensions[i].height = 45

wb.save("Customer_Analytics_Assessment.xlsx")
print("Excel workbook saved!")
