import warnings; warnings.filterwarnings('ignore')
from bench import *
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
NUM=['days_since_jump','drop_from_peak']; A=NUM+['jumped_today','tomorrow_weekday']
def feats(p):
    f=build_features(p); f['jumped_today']=((p.diff().round(4)>=.05)&(p.index.to_series().diff()==pd.Timedelta(days=1))).astype(int); return f
def mk(city=False):
    return make_pipeline(make_column_transformer((StandardScaler(),NUM),('passthrough',['jumped_today']),(OneHotEncoder(handle_unknown='ignore'),['tomorrow_weekday']+(['city'] if city else []))),LogisticRegression(max_iter=2000))
m=pd.read_csv('../data/aaa_metro_regular_midwest.csv',parse_dates=['date']); m=m[m.date<HOLDOUT]
col=[c for c in m.columns if c not in('date','state','metro')][0]
f0=feats(dev_prices()); panel=[f0.assign(city='Columbus-OH')]; kept=[]
for (s,c),g in m.groupby(['state','metro']):
    if c=='Columbus' and s in('OH','Ohio'): continue
    p=g.drop_duplicates('date').set_index('date')[col].sort_index().rename('price')
    e=p[(p.index<DEV)&(p.index>='2024-09-10')]; ch=daily_changes(e) if len(e)>5 else None
    if ch is None or len(ch)<40: continue
    if (ch>=.05).mean()>=.08 and ch.median()<0: kept.append(f'{c}-{s}'); panel.append(feats(p).assign(city=f'{c}-{s}'))
P=pd.concat(panel); print(len(kept),'cities kept:',', '.join(kept))
d=base(); a=[];b=[]
for day in d.index:
    t=f0.loc[[day]]; tr=training_rows(f0,day)
    a.append(mk().fit(tr[A],tr.jump_tomorrow).predict_proba(t[A])[0,1])
    tr=training_rows(P,day).dropna(subset=NUM)
    b.append(mk(True).fit(tr[A+['city']],tr.jump_tomorrow).predict_proba(t.assign(city='Columbus-OH')[A+['city']])[0,1])
d['A_flag']=a; d['B_pooled']=b; d['C_avg']=(d.A_flag+d.weekday)/2
print(len(d),'days',int(d.actual.sum()),'jumps'); score(d,['weekday','model','A_flag','B_pooled','C_avg'])
print('starts only (not jumped today):'); s=d[f0.jumped_today.reindex(d.index)==0]; print(len(s),int(s.actual.sum())); score(s,['weekday','model','A_flag','B_pooled','C_avg'])
d.to_csv('dev_predictions.csv')
