"""Run with Python 3, NumPy and pandas. Pass the local cross_dao directory as argument."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(sys.argv[1])
folder=root/'recovered_ballots'
audit=pd.read_csv(folder/'recovery_audit.csv').set_index('proposal_id')
parts=[]
rows=[]
for p in json.loads((root/'cross_dao_manifest.json').read_text()):
    pid=p['id']
    file=folder/(pid+'.csv')
    assert str(audit.loc[pid,'validation_passed']).lower()=='true'
    assert hashlib.sha256(file.read_bytes()).hexdigest()==audit.loc[pid,'sha256']
    d=pd.read_csv(file)
    assert len(d)==p['votes'] and d.voter.is_unique
    d=d[d.vp>0].copy()
    t=(d.created-p['start'])/(p['end']-p['start'])
    assert t.between(0,1).all()
    d['time']=t
    d['dao']=p['dao']; d['pid']=pid
    parts.append(d[['dao','pid','choice','time','vp','voter']].copy())
    for drop in (0,1,5):
        x=d if drop==0 else d[d.vp<d.vp.nlargest(drop).min()]
        assert len(x)>0
        w=x.vp/x.vp.sum()
        g=x.groupby('choice')
        n=g.size()
        variance=g.vp.var(ddof=1).fillna(0)/x.vp.sum()**2
        for cutoff in (.5,.75,.9):
            late=x.time>=cutoff
            m=late.groupby(x.choice).sum()
            expected=((m/n)*g.vp.sum()).sum()/x.vp.sum()
            actual=w[late].sum()
            sd=np.sqrt((m*(1-m/n)*variance).sum())
            rows.append(dict(dao=p['dao'],proposal=pid,cutoff=cutoff,drop_rank=drop,removed=len(d)-len(x),n=len(x),late_ballots=late.mean(),late_power=actual,expected=expected,gap_pp=100*(actual-late.mean()),adjusted_pp=100*(actual-expected),null_sd_pp=sd*100))
r=pd.DataFrame(rows)
r.to_csv('results.csv',index=False)
a=r.query('cutoff==0.75 and drop_rank==0')
assert len(a)==113 and a.n.sum()==580172
print(a.groupby('dao').agg({'n':['size','sum'],'late_ballots':'median','late_power':'median','gap_pp':'median','adjusted_pp':['median',lambda v:sum(v>1e-9)]}).to_string())
print(r.groupby(['drop_rank','cutoff']).agg({'removed':'max','gap_pp':'median','adjusted_pp':['median',lambda v:sum(v>1e-9)]}).to_string())
print(a.adjusted_pp.quantile([.25,.75]),sum(a.adjusted_pp>2*a.null_sd_pp),sum(a.adjusted_pp< -2*a.null_sd_pp))
print(r[r.cutoff==.75].groupby(['dao','drop_rank']).adjusted_pp.median())
print(a[a.dao!='Arbitrum'].adjusted_pp.median())
b=pd.concat(parts,ignore_index=True)
b.voter=b.voter.str.lower()
assert not b.duplicated(['dao','pid','voter']).any()
b['repeat']=b.groupby(['dao','voter']).pid.transform('size')>=2
b['late']=(b.time>=.75).astype(float)
b['w']=b.vp/b.groupby('pid').vp.transform('sum')
b['resid']=b.w-b.groupby(['pid','choice']).w.transform('mean')
b['contrib']=100*b.resid*b.late
b['area']=100*b.resid*b.time
b['frequent']=b.groupby(['dao','voter']).pid.transform('size')>=5
for k in ['repeat','frequent']:
    b[k+'_term']=b.contrib*b[k]
    b[k+'_power']=b.w*b[k]
out=b.groupby(['dao','pid'])[['repeat','repeat_power','repeat_term','frequent','frequent_power','frequent_term','area','contrib']].agg({k:('mean' if k in ['repeat','frequent'] else 'sum') for k in ['repeat','repeat_power','repeat_term','frequent','frequent_power','frequent_term','area','contrib']})
out['once']=out.contrib-out.repeat_term
out['rare']=out.contrib-out.frequent_term
np.testing.assert_allclose(out.contrib,a.set_index('proposal').loc[out.index.get_level_values('pid'),'adjusted_pp'],atol=1e-9)
out.to_csv('timing_components.csv')
print(out.groupby(level=0).mean().round(3).to_string())
print(out.mean().round(4),out.area.median(),sum(out.area>0))
print(out.groupby(level=0).area.agg(['median',lambda s:sum(s>0)]))
print(out.drop('Arbitrum',level=0).area.median())
for k in ['repeat','frequent']:
    residual=b.w-b.groupby(['pid','choice',k]).w.transform('mean')
    out[k+'_matched']= (100*residual*b.late).groupby([b.dao,b.pid]).sum()
    out[k+'_time']= (100*residual*b.time).groupby([b.dao,b.pid]).sum()
out.to_csv('timing_components.csv')
print(out.iloc[:,-4:].groupby(level=0).median().to_string())
print(out.iloc[:,-4:].median(),(out.iloc[:,-4:]>1e-9).sum())
print(out.drop('Arbitrum',level=0).iloc[:,-4:].median())
# Check the closed-form integral against the exact area of the step function.
for pid,group in b.groupby('pid'):
    ordered=group.sort_values('time')
    widths=np.diff(np.r_[0.,ordered.time.to_numpy(),1.])
    gaps=np.r_[0.,-100*ordered.resid.cumsum().to_numpy()]
    np.testing.assert_allclose(widths@gaps,100*group.resid.dot(group.time),atol=1e-8)
print('All integrated gaps checked.')
