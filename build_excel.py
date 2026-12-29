import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.chart import BarChart,Reference
d=pd.read_csv('data/monthly_country.csv'); N=len(d)+1
wb=Workbook(); s=wb.active; s.title='Summary'; x=wb.create_sheet('Data'); x.append(list(d.columns))
for r in d.itertuples(index=False): x.append(list(r))
x.freeze_panes='A2'; x.auto_filter.ref=x.dimensions
def block(r,col,vals,name,anchor):
    s.cell(r,1,name); s.cell(r,2,'Revenue (GBP)')
    for c in (s.cell(r,1),s.cell(r,2)): c.font=Font('Arial',bold=True)
    for i,v in enumerate(vals,r+1):
        s.cell(i,1,v); s.cell(i,2,f'=SUMIFS(Data!$C$2:$C${N},Data!${col}$2:${col}${N},A{i})').number_format='#,##0'
    ch=BarChart(); ch.title=f'Revenue by {name}'; ch.title.overlay=False; ch.legend=None; ch.roundedCorners=False
    ch.add_data(Reference(s,min_col=2,min_row=r,max_row=r+len(vals)),titles_from_data=True)
    ch.set_categories(Reference(s,min_col=1,min_row=r+1,max_row=r+len(vals)))
    ch.x_axis.delete=False; ch.y_axis.delete=False; ch.width=18; s.add_chart(ch,anchor)
    return r+len(vals)+3
r=block(1,'A',sorted(d.Month.unique()),'Month','D2')
top=d.groupby('Country').Revenue.sum().nlargest(10).index.tolist()
r=block(r,'B',top,'Country','D20')
s.cell(r,1,'Source: Online Retail II, D. Chen, UCI ML Repository, CC BY 4.0. Dec 2011 is incomplete.')
s.column_dimensions['A'].width=18; s.column_dimensions['B'].width=16
wb.save('excel/retail_dashboard.xlsx')
