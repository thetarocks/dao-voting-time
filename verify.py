import pandas as pd, numpy as np
v=pd.read_csv('external.csv')
v['url']='https://snapshot.org/#/s:gitcoindao.eth/proposal/'+v.pid
v[['pid','start','end','raw','sha256','url']].to_csv('report_links.csv',index=False)
assert v.groupby('options').positive.sum().tolist()==[5478,10860]
assert v.positive.sum()==16338 and v.raw.sum()==16353
assert ((v.area>0)&(v.contrib>0)).sum()==9
assert ((v.area<0)&(v.contrib<0)).sum()==4
assert (pd.read_csv('gitcoin_null.csv').bothpositive>=9).sum()==14
x=pd.read_csv('overlap.csv').pivot(index='pid',columns='sample',values='both')
assert (x['all']==x.disjoint).all()
a=pd.read_csv('timing_components.csv')
for dao in a.dao.unique():
    s=a[a.dao!=dao]
    t=pd.read_csv('shared_without_'+dao+'.csv')
    print(dao,len(s),s.contrib.median(),s.area.median(),sum((s.contrib>0)&(s.area>0)),t.bothpositive.quantile([.025,.975]).values)
    assert (t.bothpositive+pd.read_csv('shared_only_'+dao+'.csv').bothpositive==pd.read_csv('shared_all.csv').bothpositive).all()
