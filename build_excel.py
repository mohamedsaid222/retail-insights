from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill
from openpyxl.chart import LineChart,Reference
from openpyxl.utils import get_column_letter
DATA=Path("data/processed"); OUT=Path("excel/retail_dashboard.xlsx")
def add_df(ws,df):
    ws.append(list(df.columns))
    for row in df.itertuples(index=False,name=None): ws.append([None if pd.isna(v) else v for v in row])
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    for c in ws[1]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="17365D")
    for col in ws.columns:
        ws.column_dimensions[get_column_letter(col[0].column)].width=min(42,max(10,max((len(str(c.value)) for c in col if c.value is not None),default=10)+2))
def main():
    OUT.parent.mkdir(parents=True,exist_ok=True); load=lambda f:pd.read_csv(DATA/f)
    summary=load("returns_summary.csv"); monthly=load("monthly_reconciliation.csv")
    wb=Workbook(); s=wb.active; s.title="Summary"; s.append(["Retail Insights — Gross Sales first"]); s["A1"].font=Font(size=16,bold=True)
    s.append(["Metric","Value"])
    for r in summary.itertuples(index=False,name=None): s.append(list(r))
    s.append([]); s.append(["Methodology","Gross Sales is primary; return-to-sale allocations are inferred, not confirmed."])
    s.append(["Estimated revenue","Gross Sales less allocated inferred returns; not confirmed net revenue."])
    s.append(["Monthly attribution","Allocated returns use sale month; unallocated returns use return month. Keep separate."])
    s.column_dimensions["A"].width=50; s.column_dimensions["B"].width=90
    for c in s[2]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="17365D")
    m=wb.create_sheet("Monthly"); add_df(m,monthly)
    ch=LineChart(); ch.title="Monthly Gross Sales"; ch.add_data(Reference(m,min_col=2,min_row=1,max_row=m.max_row),titles_from_data=True); ch.set_categories(Reference(m,min_col=1,min_row=2,max_row=m.max_row)); ch.height=8; ch.width=18; m.add_chart(ch,"G2")
    for title,fn in [("Countries","country_gross.csv"),("Products","product_gross.csv"),("RFM Segments","rfm_segments_gross.csv"),("Return Classes","return_match_classes.csv"),("Allocations","return_allocations_inferred.csv"),("Returns Detail","returns_detail.csv"),("RFM Gross","rfm_gross.csv"),("RFM Estimated","rfm_estimated.csv")]:
        add_df(wb.create_sheet(title),load(fn))
    wb.calculation.fullCalcOnLoad=True; wb.calculation.forceFullCalc=True; wb.calculation.calcMode="auto"; wb.save(OUT); print(f"Created {OUT}")
if __name__=="__main__": main()
