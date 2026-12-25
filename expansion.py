"""Run in the repository root with python3 expansion.py /path/to/gitcoin.zip.
Put ui-report-<proposal ID>.csv beside the metadata ZIP. Use More > Download votes
at each Snapshot URL in extension.csv. The 13 original reports are listed in
report_links.csv. To rerun summaries without ballots use python3 expansion.py.
"""
import pandas as pd,numpy as np,sys,json,zipfile,hashlib
from pathlib import Path
def summary(x):
    print(len(x), x.positive.sum(),x.contrib.median(),x.area.median(),((x.contrib>0)&(x.area>0)).sum())
if len(sys.argv)>1:
    src=Path(sys.argv[1])
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='8af968e74f66069eff64fc38b0618e556e8f724d2b4c26ec8b14b7fbf7377faa'
    z=zipfile.ZipFile(src)
    polls=[p for n in z.namelist() if n.endswith('json') for p in json.loads(z.read(n))['poll_list']]
    sample=sorted([p for p in polls if p['end']>=1672531200 and len(p['choices'])==3 and p['state']=='closed'],key=lambda p:-p['end'])[10:30]
    counts=[1054,1041,1060,1048,1041,1183,826,1164,1374,1515,1740,1635,1144,1439,1990,1226,1211,1942,2453,1537]
    parts=[];rows=[]
    for p,n in zip(sample,counts):
        pid=p['id']
        f=src.parent/('ui-report-'+pid+'.csv')
        d=pd.read_csv(f,usecols=['address','choice','voting_power','timestamp']).rename(columns={'voting_power':'vp','address':'voter'})
        d.voter=d.voter.str.lower()
        assert d.voter.is_unique and len(d)==n and d.notna().all().all()
        assert d.choice.isin([1,2,3]).all() and d.vp.ge(0).all()
        score=d.groupby('choice').vp.sum().reindex([1,2,3],fill_value=0)
        err=max(abs(score.values-p['scores']))/score.sum()
        d=d[d.vp>0].copy()
        d['time']=(d.timestamp-p['start'])/(p['end']-p['start'])
        assert d.time.between(0,1).all() and err<1e-6,(pid,err)
        d['pid']=pid;d['dao']='Gitcoin'
        d['late']=(d.time>=.75).astype(float)
        d['w']=d.vp/d.vp.sum()
        d['resid']=d.w-d.groupby('choice').w.transform('mean')
        rows.append(dict(pid=pid,start=p['start'],end=p['end'],raw=n,positive=len(d),error=err,contrib=100*d.resid.dot(d.late),area=100*d.resid.dot(d.time),gap=100*(d.w.dot(d.late)-d.late.mean()),test='[TEST]' in p['title'],sha256=hashlib.sha256(f.read_bytes()).hexdigest(),url='https://snapshot.org/#/s:gitcoindao.eth/proposal/'+pid))
        parts.append(d)
    b=pd.concat(parts,ignore_index=True)
    out=pd.DataFrame(rows)
    print(len(b),b.voter.nunique(),out.error.max())
    out.to_csv('extension.csv',index=False)
    rng=np.random.default_rng(20261228)
    R=2000
    b['key']=pd.factorize(pd.MultiIndex.from_frame(b[['dao','voter']]))[0]
    K=b.key.max()+1
    groups=[]
    for key,g in b.groupby(['dao','pid']):
        groups.append([(x.key.to_numpy(),np.sort(x.resid.to_numpy()*100),x[['late','time']].to_numpy()) for _,x in g.groupby('choice') if len(x)>1])
    def metrics(q,d):
        return np.column_stack([np.median(q,1),np.median(d,1),((q*d)<0).sum(1),((q*d<0)&(abs(q)>=5)&(abs(d)>=5)).sum(1),((q>0)&(d>0)).sum(1)])
    arr=[]
    for i in range(0,R,16):
        keys=rng.random((16,K))
        results=[]
        for options in groups:
            s=np.zeros((16,2))
            for ids,w,z in options:
                order=keys[:,ids].argsort(axis=1)
                for j in range(2):s[:,j]+=np.einsum('ij,j->i',z[:,j][order],w)
            results.append(s)
        arr.append(np.stack(results,axis=1))
    a=np.concatenate(arr)
    pd.DataFrame({'both':((a[:,:,0]>0)&(a[:,:,1]>0)).sum(1)}).to_csv('extension_null.csv',index=False)
e0=pd.read_csv('external.csv')
if len(sys.argv)>1:
    original=[]
    for r in e0.itertuples():
        f=src.parent/('ui-report-'+r.pid+'.csv')
        assert hashlib.sha256(f.read_bytes()).hexdigest()==r.sha256
        d=pd.read_csv(f,usecols=['address','choice','voting_power','timestamp']).rename(columns={'voting_power':'vp','address':'voter'})
        d=d[d.vp>0].copy()
        d.voter=d.voter.str.lower()
        d['pid']=r.pid;d['dao']='Gitcoin'
        d['time']=(d.timestamp-r.start)/(r.end-r.start)
        d['late']=(d.time>=.75).astype(float)
        d['w']=d.vp/d.vp.sum()
        d['resid']=d.w-d.groupby('choice').w.transform('mean')
        assert abs(100*d.resid.dot(d.late)-r.contrib)<1e-8
        assert abs(100*d.resid.dot(d.time)-r.area)<1e-8
        original.append(d)
    print('Shared addresses',len(set(b.voter)&set(pd.concat(original).voter)))
    def simulate(b,seed):
        rng=np.random.default_rng(seed)
        R=2000
        b['key']=pd.factorize(pd.MultiIndex.from_frame(b[['dao','voter']]))[0]
        K=b.key.max()+1
        groups=[]
        for key,g in b.groupby(['dao','pid']):
            groups.append([(x.key.to_numpy(),np.sort(x.resid.to_numpy()*100),x[['late','time']].to_numpy()) for _,x in g.groupby('choice') if len(x)>1])
        def metrics(q,d):
            return np.column_stack([np.median(q,1),np.median(d,1),((q*d)<0).sum(1),((q*d<0)&(abs(q)>=5)&(abs(d)>=5)).sum(1),((q>0)&(d>0)).sum(1)])
        arr=[]
        for i in range(0,R,16):
            keys=rng.random((16,K))
            results=[]
            for options in groups:
                s=np.zeros((16,2))
                for ids,w,z in options:
                    order=keys[:,ids].argsort(axis=1)
                    for j in range(2):s[:,j]+=np.einsum('ij,j->i',z[:,j][order],w)
                results.append(s)
            arr.append(np.stack(results,axis=1))
        a=np.concatenate(arr)
        return ((a[:,:,0]>0)&(a[:,:,1]>0)).sum(1)
    null=pd.DataFrame({'both':simulate(b.copy(),20261228),'combined':simulate(pd.concat(parts+original,ignore_index=True),20261229)})
    null.to_csv('extension_null.csv',index=False)
x=pd.read_csv('extension.csv')
e=pd.read_csv('external.csv')
assert len(x)==20 and x.pid.is_unique and not set(x.pid)&set(e.pid)
summary(x);summary(x[~x.test]);summary(pd.concat([x,e]))
print(x.raw.sum(),x.error.max(),pd.to_datetime(x.end,unit='s').agg(['min','max']))
z=pd.read_csv('extension_null.csv').both
print(z.quantile([.025,.5,.975]),sum(z>=((x.contrib>0)&(x.area>0)).sum()))
m=pd.DataFrame(json.load(open('cross_dao_manifest.json')))[['id','start','end']]
a=pd.read_csv('results.csv').query('drop_rank==0 and cutoff==0.75').merge(m,left_on='proposal',right_on='id').rename(columns={'gap_pp':'gap'})
def score(x,targets=None):
    errors=[]
    for r in x.itertuples():
        if targets is not None and r.pid not in targets:continue
        h=x[(x.dao==r.dao)&(x.end<r.start)]
        if len(h)>=5:errors.append((r.dao,abs(r.gap),abs(r.gap-h.gap.median())))
    y=pd.DataFrame(errors,columns=['dao','zero','local'])
    print(len(y),y.zero.mean(),y.local.mean(),sum(y.local<y.zero))
    print(y.groupby('dao').mean())
    print('equal DAO',y.groupby('dao').mean().mean())
def unique(x):return x[~x.duplicated(['dao','start','end'],keep=False)]
score(unique(a));score(unique(a[a.dao!='Arbitrum']))
q=pd.read_csv('gitcoin_gaps.csv').query('cutoff==0.75').rename(columns={'proposal':'pid'})
g=pd.concat([q,x],ignore_index=True).assign(dao='Gitcoin')
print('unique windows',len(unique(g)))
score(g);score(g,set(q.pid));score(unique(g))
print('Gitcoin test',x[x.test].pid)
v=pd.read_csv('timing_components.csv').merge(m,left_on='pid',right_on='id')
u=unique(v[v.dao!='Arbitrum'])
print('unique non-Arbitrum original',len(u),u.contrib.median(),u.area.median(),((u.contrib>0)&(u.area>0)).sum())
for da,group in pd.concat([u,e.assign(dao='Gitcoin'),x.assign(dao='Gitcoin')]).groupby('dao'):
    print(da,len(group),group.contrib.median(),group.area.median(),((group.contrib>0)&(group.area>0)).sum())
for base in [v[v.dao!='Arbitrum'],u]:
    t=pd.concat([base,e,x])
    print('including Gitcoin',len(t),t.contrib.median(),t.area.median(),((t.contrib>0)&(t.area>0)).sum())
print('test removal')
score(g[~g.pid.isin(x[x.test].pid)])
print('shared windows',a[a.duplicated(['dao','start','end'],keep=False)].groupby(['dao','start']).size())

zz=pd.read_csv('extension_null.csv').combined
print('combined',zz.quantile([.025,.5,.975]),sum(zz>=15))
