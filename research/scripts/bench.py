"""Development bench. Everything here ends before 2025-09-10, the held-out test start."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[2]))
import numpy as np, pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score, log_loss
from src.data import load_prices, build_features, daily_changes
from research.pooled_test import OLD_FEATURES as FEATURES, make_old_model as make_model
from src.model import training_rows, weekday_rate, block_bootstrap
HOLDOUT=pd.Timestamp('2025-09-10'); DEV=pd.Timestamp('2025-01-15')
def dev_prices():
    p=load_prices(); return p[p.index<HOLDOUT]
def base():
    f=build_features(dev_prices()); rows=[]
    for day in f.index[f.index>=DEV]:
        tr=training_rows(f,day); t=f.loc[[day]]
        if np.isnan(t.jump_tomorrow.iloc[0]): continue
        rows.append(dict(date=day,actual=t.jump_tomorrow.iloc[0],
          model=make_model().fit(tr[FEATURES],tr.jump_tomorrow).predict_proba(t[FEATURES])[0,1],
          weekday=weekday_rate(tr,t.tomorrow_weekday.iloc[0]),constant=tr.jump_tomorrow.mean()))
    return pd.DataFrame(rows).set_index('date')
def score(d,cols,ref='weekday'):
    for c in cols:
        x=block_bootstrap((d[c]-d.actual)**2-(d[ref]-d.actual)**2)
        print(f"{c:28s} brier {brier_score_loss(d.actual,d[c]):.4f} logloss {log_loss(d.actual,d[c]):.4f} auc {roc_auc_score(d.actual,d[c]):.3f} vs {ref} {x['mean']:+.4f} [{x['low']:+.4f},{x['high']:+.4f}]")
if __name__=='__main__':
    d=base(); print(len(d),'days',int(d.actual.sum()),'jumps',d.index.min().date(),d.index.max().date()); score(d,['constant','weekday','model'])
