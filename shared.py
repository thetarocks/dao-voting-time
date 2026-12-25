"""Companion sensitivity benchmark. One random priority per DAO-address each run."""
from study import b,out,np,pd
rng=np.random.default_rng(20261226)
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
for name,mask in [('all',np.ones(len(out),bool)),*[('without_'+v,out.index.get_level_values(0)!=v) for v in ['Arbitrum','ENS','Aave','Uniswap']],*[('only_'+v,out.index.get_level_values(0)==v) for v in ['Arbitrum','ENS','Aave','Uniswap']]]:
    q,d=a[:,mask,0],a[:,mask,1]
    r=pd.DataFrame(metrics(q,d),columns=['quarter','delay','opposite','opposite5','bothpositive'])
    r.to_csv('shared_'+name+'.csv',index=False)
    print(name,metrics(out.contrib.values[None,mask],out.area.values[None,mask]),r.quantile([.025,.5,.975,1]))
