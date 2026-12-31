from __future__ import annotations
import argparse, json, time
from bisect import bisect_left
from pathlib import Path
import numpy as np
import pandas as pd

REQUIRED={"Invoice","StockCode","Description","Quantity","InvoiceDate","Price","CustomerID","Country"}
SEGMENTS=["Champions","Loyal","Loyal at risk","Recent","Needs attention","Lost"]

def prepare_raw(raw):
    missing=REQUIRED-set(raw.columns)
    if missing: raise ValueError(f"Missing required columns: {sorted(missing)}")
    d=raw.copy()
    d["Invoice"]=d["Invoice"].astype("string").str.strip()
    d["StockCode"]=d["StockCode"].astype("string").str.strip()
    d["InvoiceDate"]=pd.to_datetime(d["InvoiceDate"],errors="coerce")
    d["Quantity"]=pd.to_numeric(d["Quantity"],errors="coerce")
    d["Price"]=pd.to_numeric(d["Price"],errors="coerce")
    before=len(d); d=d.drop_duplicates().copy()
    return d,before-len(d)

def build_returns(d):
    d=d[d.StockCode.str.match(r"^\d{5}",na=False)].copy()
    d["_source_row"]=np.arange(len(d),dtype=np.int64)
    cancel=d.Invoice.str.startswith("C",na=False)
    valid=d.InvoiceDate.notna() & d.Price.notna()
    sales=d[~cancel & valid & (d.Quantity>0) & (d.Price>0)].reset_index(drop=True)
    returns=d[cancel & valid & (d.Quantity<0) & (d.Price>0)].sort_values(["InvoiceDate","_source_row"],kind="stable").reset_index(drop=True)
    qty=sales.Quantity.to_numpy(dtype=np.int64); price=sales.Price.to_numpy(float)
    pence=np.rint(price*100).astype(np.int64)
    dates=sales.InvoiceDate.to_numpy(dtype="datetime64[ns]").astype("int64")
    source=sales._source_row.to_numpy(dtype=np.int64); remaining=qty.copy()
    all_idx={}; price_idx={}
    for i,row in enumerate(sales.itertuples(index=False)):
        if pd.isna(row.CustomerID): continue
        key=(row.CustomerID,str(row.StockCode).upper().strip())
        entry=(int(dates[i]),int(source[i]),i)
        all_idx.setdefault(key,[]).append(entry)
        price_idx.setdefault(key,{}).setdefault(int(pence[i]),[]).append(entry)
    for v in all_idx.values(): v.sort()
    for m in price_idx.values():
        for v in m.values(): v.sort()
    cancel_ns=returns.InvoiceDate.to_numpy(dtype="datetime64[ns]").astype("int64")
    classes=[]; links=[]
    for ci,row in enumerate(returns.itertuples(index=False)):
        if pd.isna(row.CustomerID):
            classes.append("unmatched: no CustomerID"); continue
        key=(row.CustomerID,str(row.StockCode).upper().strip())
        prior=all_idx.get(key,[])
        if bisect_left(prior,(int(cancel_ns[ci]),-1,-1))==0:
            classes.append("unmatched: no earlier sale"); continue
        same=price_idx.get(key,{}).get(int(np.rint(float(row.Price)*100)),[])
        cut=bisect_left(same,(int(cancel_ns[ci]),-1,-1))
        eligible=same[:cut]
        if not eligible:
            classes.append("ambiguous: different price only"); continue
        candidates=[e[2] for e in sorted(eligible,key=lambda e:(-e[0],e[1])) if remaining[e[2]]>0]
        if not candidates:
            classes.append("unmatched: sales already used up"); continue
        requested=int(-row.Quantity); available=sum(int(remaining[i]) for i in candidates)
        if available<requested: label="ambiguous: exceeds available quantity"
        elif len(candidates)==1 and remaining[candidates[0]]==requested and qty[candidates[0]]==requested: label="exact, one candidate"
        elif len(candidates)==1: label="partial, one candidate"
        else: label="ambiguous: partial, several candidates"
        classes.append(label); left=requested
        for si in candidates:
            q=min(left,int(remaining[si]))
            if q:
                links.append((ci,si,q,round(q*price[si],2)))
                remaining[si]-=q; left-=q
            if left==0: break
    a=pd.DataFrame(links,columns=["cancel_i","sale_i","Quantity","Value"])
    returns["match_class"]=classes
    returns["ReturnValue"]=(-returns.Quantity*returns.Price).round(2)
    alloc=a.groupby("cancel_i").Value.sum() if len(a) else pd.Series(dtype=float)
    returns["AllocatedValue"]=alloc.reindex(returns.index,fill_value=0).astype(float)
    returns["UnallocatedValue"]=(returns.ReturnValue-returns.AllocatedValue).round(2)
    sales["SoldQuantity"]=qty; sales["ReturnedQuantity"]=qty-remaining
    sales["RemainingQuantity"]=remaining
    sales["GrossSales"]=(qty*sales.Price.to_numpy()).round(2)
    sales["AllocatedReturns"]=(sales.ReturnedQuantity*sales.Price).round(2)
    sales["EstimatedRevenue"]=(remaining*sales.Price.to_numpy()).round(2)
    sales["Month"]=sales.InvoiceDate.dt.strftime("%Y-%m")
    net=sales[sales.RemainingQuantity>0].copy()
    net["Quantity"]=net.RemainingQuantity; net["Revenue"]=net.EstimatedRevenue
    if len(a):
        si=a.sale_i.to_numpy(); ci=a.cancel_i.to_numpy()
        allocation=pd.DataFrame({"CancelInvoice":returns.Invoice.to_numpy()[ci],"SaleInvoice":sales.Invoice.to_numpy()[si],
          "CustomerID":sales.CustomerID.to_numpy()[si],"StockCode":sales.StockCode.to_numpy()[si],
          "SaleCountry":sales.Country.to_numpy()[si],"SaleDate":sales.InvoiceDate.to_numpy()[si],
          "SaleMonth":sales.Month.to_numpy()[si],"Price":price[si],"Quantity":a.Quantity.to_numpy(),
          "Value":a.Value.to_numpy(),"match_class":returns.match_class.to_numpy()[ci],"status":"inferred"})
        assert (dates[si]<cancel_ns[ci]).all()
        assert (pence[si]==np.rint(returns.Price.to_numpy()[ci]*100).astype(np.int64)).all()
        assert (sales.CustomerID.to_numpy()[si]==returns.CustomerID.to_numpy()[ci]).all()
        assert (sales.StockCode.to_numpy()[si]==returns.StockCode.to_numpy()[ci]).all()
    else:
        allocation=pd.DataFrame(columns=["CancelInvoice","SaleInvoice","CustomerID","StockCode","SaleCountry","SaleDate","SaleMonth","Price","Quantity","Value","match_class","status"])
    assert (remaining>=0).all()
    assert np.isclose(sales.GrossSales.sum()-allocation.Value.sum(),sales.EstimatedRevenue.sum(),atol=.01)
    assert np.isclose(returns.AllocatedValue.sum()+returns.UnallocatedValue.sum(),returns.ReturnValue.sum(),atol=.01)
    for frame in (sales,net,returns): frame.drop(columns=["_source_row"],inplace=True,errors="ignore")
    return sales,net,returns,allocation

def segment(r,f):
    if r>=4 and f>=4: return "Champions"
    if f>=4: return "Loyal at risk" if r<=2 else "Loyal"
    if r>=4: return "Recent"
    return "Lost" if r<=2 else "Needs attention"

def calculate_rfm(sales,reference):
    x=sales.loc[sales.CustomerID.notna(),["CustomerID","Invoice","InvoiceDate","Revenue"]].copy()
    last=x.groupby("CustomerID",sort=False).InvoiceDate.max().rename("LastPurchase")
    money=x.groupby("CustomerID",sort=False).Revenue.sum().rename("Monetary")
    freq=x[["CustomerID","Invoice"]].drop_duplicates().groupby("CustomerID",sort=False).size().rename("Frequency")
    r=pd.concat([last,freq,money],axis=1)
    r["Recency"]=(reference-r.pop("LastPurchase")).dt.days
    rec=r.Recency; f=r.Frequency
    r["R"]=np.select([rec<=19,rec<=59,rec<=187,rec<=409],[5,4,3,2],default=1).astype("int8")
    r["F"]=np.select([f>=9,f>=5,f>=3,f>=2],[5,4,3,2],default=1).astype("int8")
    r["Segment"]=[segment(int(a),int(b)) for a,b in zip(r.R,r.F)]
    return r

def segment_summary(r):
    x=r.groupby("Segment").agg(Customers=("R","size"),Revenue=("Monetary","sum"),MedianRecency=("Recency","median"),MedianFrequency=("Frequency","median"))
    x["RevenueSharePct"]=100*x.Revenue/x.Revenue.sum()
    return x.reindex(SEGMENTS).fillna(0)

def dashboard_data(gross,rfm,returns):
    months=sorted(gross.Month.unique())
    month=gross.groupby("Month").agg(revenue=("GrossSales","sum"),orders=("Invoice","nunique")).reindex(months,fill_value=0)
    top=gross.groupby("Country").GrossSales.sum().nlargest(10).index.tolist()
    def tops(frame):
        g=frame.groupby(["StockCode","Description"],dropna=False).GrossSales.sum().sort_values(ascending=False).head(5)
        return [[str(k[1])[:100],int(round(v))] for k,v in g.items()]
    countries={"All countries":{"r":[int(round(x)) for x in month.revenue],"o":[int(x) for x in month.orders],"p":tops(gross)}}
    for c in top:
        m=gross[gross.Country==c].groupby("Month").agg(r=("GrossSales","sum"),o=("Invoice","nunique")).reindex(months,fill_value=0)
        countries[c]={"r":[int(round(x)) for x in m.r],"o":[int(x) for x in m.o],"p":tops(gross[gross.Country==c])}
    s=segment_summary(rfm)
    segs=[[n,int(s.loc[n,"Customers"]),round(float(s.loc[n,"Revenue"]),2),float(s.loc[n,"MedianRecency"]),float(s.loc[n,"MedianFrequency"])] for n in SEGMENTS]
    ret={"gross_sales":round(float(gross.GrossSales.sum()),2),"total_product_returns":round(float(returns.ReturnValue.sum()),2),
      "allocated_returns_inferred":round(float(returns.AllocatedValue.sum()),2),"unallocated_returns":round(float(returns.UnallocatedValue.sum()),2),
      "estimated_revenue_after_allocated_returns":round(float(gross.GrossSales.sum()-returns.AllocatedValue.sum()),2)}
    c=returns.groupby("match_class").agg(lines=("Invoice","size"),value=("ReturnValue","sum"),allocated=("AllocatedValue","sum"),unallocated=("UnallocatedValue","sum")).sort_values("value",ascending=False)
    ret["classes"]=[[str(k),int(v.lines),round(float(v.value),2),round(float(v.allocated),2),round(float(v.unallocated),2)] for k,v in c.iterrows()]
    return {"m":months,"c":countries,"s":segs,"returns":ret}

def run(input_path,out_dir):
    t=time.time(); out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    raw=pd.read_csv(input_path,dtype={"Invoice":"string","StockCode":"string"}); raw_rows=len(raw)
    d,dupes=prepare_raw(raw); del raw
    sales,net,returns,links=build_returns(d); del d
    ref=sales.InvoiceDate.max()+pd.Timedelta(days=1)
    gross=float(sales.GrossSales.sum()); total=float(returns.ReturnValue.sum()); allocated=float(returns.AllocatedValue.sum()); unallocated=float(returns.UnallocatedValue.sum())
    pd.DataFrame({"Metric":["Raw rows","Exact duplicate rows removed","Gross Sales","Total Product Returns","Allocated Returns (Inferred)","Unallocated Returns","Revenue after Allocated Returns (Estimated)"],"Value":[raw_rows,dupes,gross,total,allocated,unallocated,gross-allocated]}).to_csv(out/"returns_summary.csv",index=False)
    returns.to_csv(out/"returns_detail.csv",index=False)
    links.to_csv(out/"return_allocations_inferred.csv",index=False)
    returns[returns.UnallocatedValue>0].to_csv(out/"returns_unallocated.csv",index=False)
    classes=returns.groupby("match_class").agg(ReturnLines=("Invoice","size"),ReturnValue=("ReturnValue","sum"),AllocatedValue=("AllocatedValue","sum"),UnallocatedValue=("UnallocatedValue","sum")).round(2)
    classes.index.name="match_class"; classes.to_csv(out/"return_match_classes.csv")
    gm=sales.groupby("Month").GrossSales.sum().rename("GrossSales")
    em=net.groupby("Month").Revenue.sum().rename("EstimatedRevenueAfterAllocatedReturns")
    am=links.groupby("SaleMonth").Value.sum().rename("AllocatedReturnsBySaleMonth") if len(links) else pd.Series(dtype=float)
    um=returns.assign(ReturnMonth=returns.InvoiceDate.dt.strftime("%Y-%m")).groupby("ReturnMonth").UnallocatedValue.sum().rename("UnallocatedReturnsByReturnMonth")
    pd.concat([gm,em,am,um],axis=1).fillna(0).reset_index(names="Month").to_csv(out/"monthly_reconciliation.csv",index=False)
    cg=sales.groupby("Country").GrossSales.sum().rename("GrossSales")
    ca=links.groupby("SaleCountry").Value.sum().rename("AllocatedReturnsBySaleCountry") if len(links) else pd.Series(dtype=float)
    c=pd.concat([cg,ca],axis=1).fillna(0); c["EstimatedRevenueAfterAllocatedReturns"]=c.GrossSales-c.AllocatedReturnsBySaleCountry; c.index.name="Country"; c.sort_values("GrossSales",ascending=False).to_csv(out/"country_gross.csv")
    pg=sales.groupby("StockCode").GrossSales.sum().rename("GrossSales")
    pa=links.groupby("StockCode").Value.sum().rename("AllocatedReturnsBySaleProduct") if len(links) else pd.Series(dtype=float)
    p=pd.concat([pg,pa],axis=1).fillna(0); p["EstimatedRevenueAfterAllocatedReturns"]=p.GrossSales-p.AllocatedReturnsBySaleProduct
    desc=sales.dropna(subset=["Description"]).drop_duplicates("StockCode").set_index("StockCode").Description
    p.insert(0,"Description",desc); p.index.name="StockCode"; p.sort_values("GrossSales",ascending=False).to_csv(out/"product_gross.csv")
    net.groupby("Country").Revenue.sum().rename("EstimatedRevenue").to_csv(out/"country_estimated.csv")
    net.groupby("StockCode").Revenue.sum().rename("EstimatedRevenue").to_csv(out/"product_estimated.csv")
    gr=calculate_rfm(sales.rename(columns={"GrossSales":"Revenue"}),ref); er=calculate_rfm(net,ref)
    gr.to_csv(out/"rfm_gross.csv"); er.to_csv(out/"rfm_estimated.csv")
    segment_summary(gr).to_csv(out/"rfm_segments_gross.csv"); segment_summary(er).to_csv(out/"rfm_segments_estimated.csv")
    (out/"dashboard_data.json").write_text(json.dumps(dashboard_data(sales,gr,returns),ensure_ascii=False),encoding="utf-8")
    report={"raw_rows":raw_rows,"duplicates_removed":dupes,"sales_rows":len(sales),"return_rows":len(returns),"allocation_rows":len(links),
      "gross_sales":round(gross,2),"total_returns":round(total,2),"allocated_returns":round(allocated,2),"unallocated_returns":round(unallocated,2),
      "estimated_revenue_after_allocated_returns":round(gross-allocated,2),"gross_rfm_customers":len(gr),"estimated_rfm_customers":len(er),
      "invariants":{"returns_reconcile":bool(np.isclose(allocated+unallocated,total,atol=.01)),"estimated_reconciles":bool(np.isclose(gross-allocated,net.Revenue.sum(),atol=.01)),"no_negative_remaining":bool((sales.RemainingQuantity>=0).all()),"all_allocations_inferred":bool((links.status=="inferred").all())}}
    (out/"verification_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2)); print("Completed in %.1fs"%(time.time()-t))

def selftest():
    def frame(*rows):
        return pd.DataFrame([{"Invoice":i,"StockCode":"11111","Description":"test","Quantity":q,"InvoiceDate":pd.Timestamp(dt),"Price":p,"CustomerID":c,"Country":"UK"} for i,q,dt,p,c in rows])
    d,_=prepare_raw(frame(("S1",10,"2011-01-01",2,1),("C2",-4,"2011-01-02",2,1),("C3",-10,"2011-01-03",2,1)))
    s,n,r,a=build_returns(d); assert list(zip(a.CancelInvoice,a.Quantity))==[("C2",4),("C3",6)]
    d,_=prepare_raw(frame(("S",10,"2011-01-01 10:00",2,1),("C",-10,"2011-01-01 10:00",2,1)))
    s,n,r,a=build_returns(d); assert len(a)==0
    d,_=prepare_raw(frame(("S",5,"2011-01-01",10,1),("C",-5,"2011-01-02",10.01,1)))
    s,n,r,a=build_returns(d); assert len(a)==0 and r.match_class.iloc[0]=="ambiguous: different price only"
    d,_=prepare_raw(frame(("C",-5,"2011-01-02",10,1))); s,n,r,a=build_returns(d); assert r.UnallocatedValue.iloc[0]==50
    d,_=prepare_raw(frame(("S1",3,"2011-01-01",2,1),("S2",3,"2011-01-01",2,1),("C",-3,"2011-01-02",2,1)))
    s,n,r,a=build_returns(d); assert a.SaleInvoice.tolist()==["S1"]
    d,_=prepare_raw(frame(("OLD",5,"2011-01-01",2,1),("NEW",3,"2011-01-02",2,1),("C",-5,"2011-01-03",2,1)))
    s,n,r,a=build_returns(d); assert list(zip(a.SaleInvoice,a.Quantity))==[("NEW",3),("OLD",2)]
    f=pd.DataFrame({"CustomerID":[1,2,3],"Invoice":["a","b","c"],"InvoiceDate":pd.to_datetime(["2020-01-01"]*3),"Revenue":[10,10,10]})
    a=calculate_rfm(f,pd.Timestamp("2020-01-02")); b=calculate_rfm(f.sample(frac=1,random_state=4),pd.Timestamp("2020-01-02")); pd.testing.assert_frame_equal(a.sort_index(),b.sort_index())
    assert a.R.nunique()==1 and a.F.nunique()==1
    assert [int(np.select([x<=19,x<=59,x<=187,x<=409],[5,4,3,2],default=1)) for x in [19,20,59,60,187,188,409,410]]==[5,4,4,3,3,2,2,1]
    assert [int(np.select([x>=9,x>=5,x>=3,x>=2],[5,4,3,2],default=1)) for x in [1,2,3,4,5,8,9]]==[1,2,3,3,4,4,5]
    print("PASS: 8 synthetic checks (chronology, strict timestamp, penny mismatch, unmatched, deterministic tie, LIFO, tie-aware ties/order, RFM boundaries).")

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--input",default="data/raw.csv"); p.add_argument("--out",default="data/processed"); p.add_argument("--test",action="store_true"); a=p.parse_args()
    if a.test: selftest()
    else: run(a.input,a.out)
