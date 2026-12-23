"""Counts only, before the held-out period. python -I leadlag.py DATA_DIR
Every row with date >= 2025-09-10 is dropped on load, so day t+1 is at most 2025-09-09."""
import sys, numpy as np, pandas as pd
D=sys.argv[1]; J=0.05; END=pd.Timestamp("2025-09-10")
a=pd.read_csv(D+"/aaa_metro_regular_midwest.csv",parse_dates=["date"]); a=a[a.date<END]
s=pd.read_csv(D+"/aaa_state_regular_all_us.csv",parse_dates=["date"]); s=s[(s.date<END)&s.state.isin(["OH","IN","KY","MI","IL"])]
a=a[a.state.isin(["OH","IN","KY","MI","IL"])]; a["m"]=a.state+" "+a.metro; s["m"]="state avg "+s.state
P=pd.concat([a[["date","m","regular"]],s[["date","m","regular"]]]).pivot(index="date",columns="m",values="regular").asfreq("D")
assert P.index.max()<END
C="OH Columbus"; ch=P.diff().round(4)          # NaN unless both days exist
c0,c1=ch[C],ch[C].shift(-1)
ok=c0.notna()&c1.notna(); y=(c1>=J)[ok]; own=(c0>=J)[ok]
print("pairs in window",int(c0.notna().sum()),"usable t (t-1,t,t+1 all present)",int(ok.sum()),"Columbus jumps on t+1",int(y.sum()),"| Columbus jumps in any pair",int((c0>=J).sum()))
wd=y.index.dayofweek; wrate=y.groupby(wd).transform("mean")
rows=[]
for m in P.columns.drop(C):
    x=ch[m][ok]; v=x.notna(); mj=(x>=J)&v; lead=mj&~own
    allm=ch[m].notna()&c0.notna()
    rows.append(dict(metro=m,n=int(v.sum()),jumps_t=int(mj.sum()),then_cbus=int((mj&y).sum()),
      no_jump_t=int((v&~mj).sum()),then_cbus_no=int((v&~mj&y).sum()),
      jumps_t_cbus_not_yet=int(lead.sum()),lead_then_cbus=int((lead&y).sum()),
      weekday_expected=round(float(wrate[lead].sum()),1),
      same_day_both=int(((ch[m]>=J)&(c0>=J)&allm).sum()),
      cbus_first_then_metro=int((own&~mj&(ch[m].shift(-1)[ok]>=J)).sum())))
r=pd.DataFrame(rows).sort_values("lead_then_cbus",ascending=False); r.to_csv(D+"/leadlag_counts_pre_2025-09-10.csv",index=False)
key=["Dayton","Cincinnati","Cleveland","Toledo","Akron","OH Springfield","Lima","Mansfield","Canton","Youngstown","Indianapolis","Fort Wayne","Louisville","Lexington","Covington","Detroit","Grand Rapids","Chicago Metro","state avg"]
pd.set_option("display.width",250)
print("TOP by count\n",r.head(12).to_string(index=False)); print("KEY\n",r[r.metro.str.contains("|".join(key))].to_string(index=False))
met=[m for m in P.columns if m!=C and not m.startswith("state")]
near=[m for m in met if m[:2] in("OH","IN","KY","MI")]
share=(ch[near][ok]>=J).mean(axis=1)
print("\nShare of the",len(near),"other OH/IN/KY/MI metros jumping on t, Columbus not jumping on t")
b=pd.cut(share[~own],[-.01,0,.1,.25,.5,1]); print(pd.DataFrame(dict(y=y[~own],w=wrate[~own])).groupby(b,observed=False).agg(days=("y","size"),cbus_jump=("y","sum"),weekday_expected=("w","sum")).round(1).to_string())
print("\nAt Columbus jumps with both neighbours known: share of near metros jumping t-1, same day, t+1")
sh=(ch[near]>=J).sum(axis=1)/ch[near].notna().sum(axis=1)
jd=c0.index[c0>=J]; t=pd.DataFrame({k:sh.shift(k).reindex(jd) for k in(1,0,-1)}).dropna(); t.columns=["day before","same day","day after"]; print(len(t),t.mean().round(3).to_dict())
print("\nColumbus own small rise on t (0 to <5c)")
for lab,q in [("fell/flat",c0<=0),("rose <5c",(c0>0)&(c0<J)),("jumped",c0>=J)]: q=q[ok]; print(lab,int(q.sum()),"days, then jump",int((q&y).sum()),"weekday expected",round(float(wrate[q].sum()),1))
