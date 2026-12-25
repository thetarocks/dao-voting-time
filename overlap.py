from external import *
root=Path(sys.argv[2])
manifest=json.loads((root/'cross_dao_manifest.json').read_text())
assert not set(out.index).intersection(p['id'] for p in manifest)
prior=set()
for p in manifest:
    prior.update(pd.read_csv(root/'recovered_ballots'/(p['id']+'.csv'),usecols=['voter']).voter.str.lower())
records=[]
for label,subset in [('disjoint',b[~b.voter.isin(prior)]),('all',b)]:
    print(label,len(subset),subset.voter.nunique())
    for pid,x in subset.groupby('pid'):
        w=x.vp/x.vp.sum()
        expected=w.groupby(x.choice).transform('mean')
        q=100*(w.dot(x.late)-expected.dot(x.late))
        d=100*(w.dot(x.time)-expected.dot(x.time))
        if label=='all':np.testing.assert_allclose([q,d],out.loc[pid,['contrib','area']].values.astype(float),atol=1e-9)
        records.append([label,pid,len(x),q,d,int(q>0 and d>0)])
r=pd.DataFrame(records,columns=['sample','pid','n','quarter','delay','both'])
r.to_csv('overlap.csv',index=False)
print(r.groupby('sample').agg({'n':'min','quarter':'median','delay':'median','both':'sum'}))
