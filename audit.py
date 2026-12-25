import pandas as pd,numpy as np
a=pd.read_csv('results.csv').query('drop_rank==0').copy()
assert len(a)==339 and not a.duplicated(['proposal','cutoff']).any()
a['gap']=100*(a.late_power-a.late_ballots)
assert np.allclose(a.gap,a.gap_pp)
for c,x in a.groupby('cutoff'):
 print(c,len(x),x.gap.median(),x.gap.abs().median(),(x.gap>=10).sum(),(x.gap<=-10).sum(),((x.late_ballots<.5)&(x.late_power>=.5)).sum(),((x.late_ballots>=.5)&(x.late_power<.5)).sum())
 print(x.groupby('dao').gap.median())
v=pd.read_csv('timing_components.csv')
for d,g in list(v.groupby('dao'))+[('Gitcoin',pd.read_csv('external.csv'))]:
 n=((g.area>0)&(g.contrib>0)).sum()
 z=pd.read_csv('gitcoin_null.csv' if d=='Gitcoin' else 'shared_only_'+d+'.csv').bothpositive
 assert len(z)==2000
 print(d,n,z.median(),(z>=n).sum(),(1+(z>=n).sum())/2001)
import json
m=pd.DataFrame(json.load(open('cross_dao_manifest.json')))[['id','start','end']]
a=a.merge(m,left_on='proposal',right_on='id',validate='many_to_one')
assert len(a)==339
for c,x in a.groupby('cutoff'):
 errors=[]
 for r in x.itertuples():
  h=x[(x.dao==r.dao)&(x.end<r.start)]
  if len(h)>=5:
   errors.append((r.dao,r.proposal,abs(r.gap),abs(r.gap-h.gap.median()),abs(r.gap-x[x.end<r.start].gap.median())))
 y=pd.DataFrame(errors,columns=['dao','proposal','zero','local','pool'])
 print(c,len(y),y.mean(numeric_only=True),y.groupby('dao').mean(numeric_only=True),y.dao.value_counts(),(y.local<y.zero).sum())
 y.to_csv('history_'+str(c)+'.csv',index=False)
 print(y[y.dao!='Arbitrum'].mean(numeric_only=True))
