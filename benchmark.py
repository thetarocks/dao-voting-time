"""Run with the same argument as study.py. Only aggregate results leave memory."""
from study import b,out,np,pd
rng=np.random.default_rng(20261225)
R=2000
def metrics(q,d):
    return np.column_stack([np.median(q,1),np.median(d,1),((q*d)<0).sum(1),((q*d<0)&(abs(q)>=5)&(abs(d)>=5)).sum(1),((q>0)&(d>0)).sum(1)])
Q=[];D=[]
for key,g in b.groupby(['dao','pid']):
    s=np.zeros((R,2))
    for _,x in g.groupby('choice'):
        w=x.resid.to_numpy()*100
        if len(w)<2:continue
        z=x[['late','time']].to_numpy()
        for start in range(0,R,32):
            end=min(R,start+32)
            perm=rng.permuted(np.broadcast_to(w,(end-start,len(w))),axis=1)
            s[start:end]+=np.einsum('ij,jk->ik',perm,z,optimize=False)
    Q.append(s[:,0]);D.append(s[:,1])
q=out.contrib.to_numpy();d=out.area.to_numpy()
cols=['quarter','delay','opposite','opposite5','bothpositive']
a=pd.DataFrame(metrics(np.array(Q).T,np.array(D).T),columns=cols)
a.to_csv('shuffles.csv',index=False)
print('observed',metrics(q[None,:],d[None,:]))
print(a.quantile([.025,.5,.975]))
print(pd.crosstab(out.index.get_level_values(0),((q*d<0)&(abs(q)>=5)&(abs(d)>=5))))
print(pd.crosstab(out.index.get_level_values(0),q*d<0))
print(out.loc[q*d<0,['area','contrib']].round(1).to_string())
