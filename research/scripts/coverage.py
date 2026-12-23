"""Coverage only (no relationships, so test-period dates are fine). python -I coverage.py DATA_DIR COLUMBUS_CSV"""
import sys, pandas as pd
D,P=sys.argv[1:3]
a=pd.read_csv(D+'/aaa_metro_regular_all_us.csv');p=pd.read_csv(P)
c=a[(a.state=='OH')&(a.metro=='Columbus')]
m=c.merge(p,on='date',how='outer')
print('Columbus vs project file: rows',len(m),'max abs diff',(m.regular-m.regular_usd_per_gallon).abs().max(),'missing',int(m[['regular','regular_usd_per_gallon']].isna().sum().sum()))
def cov(g):
    d=pd.to_datetime(g.date).sort_values(); gap=d.diff().dt.days; r=gap[d>='2024-10-01']
    return pd.Series(dict(days=len(d),first=d.min().date(),last=d.max().date(),one_day_pairs=int((gap==1).sum()),
      longest_gap_days=int(gap.max()),longest_gap_since_2024_10=int(r.max()),days_before_test=int((d<'2025-09-10').sum())))
w=pd.read_csv(D+'/aaa_metro_regular_midwest.csv')
t=w.groupby(['state','metro']).apply(cov,include_groups=False).reset_index(); t.to_csv(D+'/coverage_midwest_metros.csv',index=False)
print(len(t),'metros');print(t[t.state.isin(['OH','IN','KY','MI','IL'])].to_string())
s=pd.read_csv(D+'/aaa_state_regular_all_us.csv').groupby('state').apply(cov,include_groups=False).reset_index()
s.to_csv(D+'/coverage_states.csv',index=False);print(len(s));print(s[s.state.isin(['OH','IN','KY','MI','IL','WV','PA'])].to_string())
d=pd.to_datetime(c.date).sort_values().reset_index(drop=True);g=d.diff().dt.days
print('Columbus gaps >=5 days:',[(str(d[i-1].date()),str(d[i].date()),int(g[i])) for i in g[g>=5].index])
k=pd.read_csv(D+'/aaa_collection_times.csv',parse_dates=['date','first_commit_utc'])
k['h']=(k.first_commit_utc.dt.tz_localize(None)-k.date).dt.total_seconds()/3600
print(k.groupby('kind').h.describe().to_string());print('metro collected >48h after label',int((k[k.kind=='metro'].h>48).sum()))
