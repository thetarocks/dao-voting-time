from load_gitcoin import *
import numpy as np,pandas as pd
counts=[2914,1281,1289,1039,1036,1119,1000,1096,1088,1088,1086,1094,1223]
assert len(sample)==len(counts)
parts=[]; rows=[]
for p,n in zip(sample,counts):
    pid=p['id']
    f=src.parent/('ui-report-'+pid+'.csv')
    d=pd.read_csv(f,usecols=['address','choice','voting_power','timestamp']).rename(columns={'voting_power':'vp','address':'voter'})
    d.voter=d.voter.str.lower()
    assert d.voter.is_unique and len(d)==n and d.notna().all().all()
    assert d.choice.isin(range(1,len(p['choices'])+1)).all() and d.vp.ge(0).all()
    score=d.groupby('choice').vp.sum().reindex(range(1,len(p['choices'])+1),fill_value=0)
    err=max(abs(score.values-p['scores']))/score.sum()
    d=d[d.vp>0].copy()
    d['time']=(d.timestamp-p['start'])/(p['end']-p['start'])
    assert d.time.between(0,1).all()
    d['pid']=pid;d['dao']='Gitcoin'
    d['late']=(d.time>=.75).astype(float)
    d['w']=d.vp/d.vp.sum()
    d['resid']=d.w-d.groupby('choice').w.transform('mean')
    q=100*d.resid.dot(d.late);delay=100*d.resid.dot(d.time)
    rows.append(dict(pid=pid,start=p['start'],end=p['end'],options=len(score),raw=n,positive=len(d),error=err,contrib=q,area=delay,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    parts.append(d)
out=pd.DataFrame(rows).set_index('pid')
print(out[['positive','error','contrib','area']].round(8).to_string(index=False))
assert out.error.max()<1e-6
out.to_csv('external.csv')
b=pd.concat(parts,ignore_index=True)
print(out.raw.sum(),len(b),b.voter.nunique(),out[['contrib','area']].median(),(out[['contrib','area']]>0).sum(),((out.contrib>0)&(out.area>0)).sum())
print(pd.to_datetime(out.end,unit='s').dt.date)
