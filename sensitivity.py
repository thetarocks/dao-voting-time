"""Run with python3 sensitivity.py [directory containing the 13 Snapshot reports]."""
import csv, json, hashlib, sys
from pathlib import Path
from statistics import mean,median
def read(path):
    with open(path,encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def write(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.writer(f)
        w.writerows(rows)
m={r['id']:r for r in json.load(open('cross_dao_manifest.json'))}
data=[]
for r in read('results.csv'):
    if int(r['drop_rank']): continue
    p=m[r['proposal']]
    data.append((p['dao'],p['id'],p['start'],p['end'],float(r['cutoff']),100*(float(r['late_power'])-float(r['late_ballots']))))
assert len(data)==339
if len(sys.argv)>1:
    rows=[['proposal','start','end','cutoff','gap']]
    for r in read('external.csv'):
        file=Path(sys.argv[1])/('ui-report-'+r['pid']+'.csv')
        assert hashlib.sha256(file.read_bytes()).hexdigest()==r['sha256']
        a,b=int(r['start']),int(r['end'])
        votes=[(int(x['timestamp']),float(x['voting_power'])) for x in read(file) if float(x['voting_power'])>0]
        assert len(votes)==int(r['positive'])
        for c in (.5,.75,.9):
            late=[w for t,w in votes if (t-a)/(b-a)>=c]
            rows.append([r['pid'],a,b,c,100*(sum(late)/sum(w for t,w in votes)-len(late)/len(votes))])
    write('gitcoin_gaps.csv',rows)
else:
    # Aggregate checkpoint data derived from the reports listed in report_links.csv.
    Path('gitcoin_gaps.csv').write_text("""proposal,start,end,cutoff,gap
0xd43f0a882b581e41bea6c0b162f2eab3b425a8cea5cbfa6da65e11a21ce364be,1698684508,1699289308,0.5,12.421820851968981
0xd43f0a882b581e41bea6c0b162f2eab3b425a8cea5cbfa6da65e11a21ce364be,1698684508,1699289308,0.75,22.17318380812927
0xd43f0a882b581e41bea6c0b162f2eab3b425a8cea5cbfa6da65e11a21ce364be,1698684508,1699289308,0.9,28.29401104905274
0x6f1fa6b220417aa52ad566cfeb83c7e820f146a02eb04c754389a615035502df,1677390483,1677862800,0.5,-5.6231933528318265
0x6f1fa6b220417aa52ad566cfeb83c7e820f146a02eb04c754389a615035502df,1677390483,1677862800,0.75,-7.263532393969408
0x6f1fa6b220417aa52ad566cfeb83c7e820f146a02eb04c754389a615035502df,1677390483,1677862800,0.9,-3.4751965355518366
0xd87e0ae2a52d68860616dd21d4e0ddc552d672712d2e11a52e08a27213106108,1676391960,1677007800,0.5,28.90834730597918
0xd87e0ae2a52d68860616dd21d4e0ddc552d672712d2e11a52e08a27213106108,1676391960,1677007800,0.75,22.73482811237598
0xd87e0ae2a52d68860616dd21d4e0ddc552d672712d2e11a52e08a27213106108,1676391960,1677007800,0.9,2.4784589712451317
0xee2ebda98e107e57eb4bb19fd63a19f52bb73c9c38225ba8da65ef40388c2318,1739205955,1739810755,0.5,-11.802469915305606
0xee2ebda98e107e57eb4bb19fd63a19f52bb73c9c38225ba8da65ef40388c2318,1739205955,1739810755,0.75,-4.116177517366708
0xee2ebda98e107e57eb4bb19fd63a19f52bb73c9c38225ba8da65ef40388c2318,1739205955,1739810755,0.9,-2.1949128628001486
0x14c223b9e68c33955ffffbcbe7a1984c0e2e8e1378f7c407dc9ae5a610d605ff,1739198246,1739803046,0.5,-12.128448093212182
0x14c223b9e68c33955ffffbcbe7a1984c0e2e8e1378f7c407dc9ae5a610d605ff,1739198246,1739803046,0.75,-4.230193948956589
0x14c223b9e68c33955ffffbcbe7a1984c0e2e8e1378f7c407dc9ae5a610d605ff,1739198246,1739803046,0.9,-2.497213743969318
0x845c3c57d7f03dcf1a1e6c2c09ba3a68006b75e409cad9345276ff4c5d8d8c38,1738846461,1739451261,0.5,54.38618465250238
0x845c3c57d7f03dcf1a1e6c2c09ba3a68006b75e409cad9345276ff4c5d8d8c38,1738846461,1739451261,0.75,23.777863181488947
0x845c3c57d7f03dcf1a1e6c2c09ba3a68006b75e409cad9345276ff4c5d8d8c38,1738846461,1739451261,0.9,-1.8628133547379369
0xb8dfbefd47373a98ac4684af50f61dad738650830f4f106347cb3c4a8dec79ab,1737655858,1738260658,0.5,57.05231162760411
0xb8dfbefd47373a98ac4684af50f61dad738650830f4f106347cb3c4a8dec79ab,1737655858,1738260658,0.75,14.523256482574054
0xb8dfbefd47373a98ac4684af50f61dad738650830f4f106347cb3c4a8dec79ab,1737655858,1738260658,0.9,21.52371945914505
0x7d5fe022bd18a1caac9528c56d4a2a47b5d6692e71168c166def489bf19b5ab6,1736978991,1737583791,0.5,48.95302135506222
0x7d5fe022bd18a1caac9528c56d4a2a47b5d6692e71168c166def489bf19b5ab6,1736978991,1737583791,0.75,32.83828304792018
0x7d5fe022bd18a1caac9528c56d4a2a47b5d6692e71168c166def489bf19b5ab6,1736978991,1737583791,0.9,19.67608374643671
0xd2b0853e328b3bdef16a526b2291a6e8a6897826dfca2d5d7a220f90ae1789f5,1736978440,1737583240,0.5,49.733531754333946
0xd2b0853e328b3bdef16a526b2291a6e8a6897826dfca2d5d7a220f90ae1789f5,1736978440,1737583240,0.75,33.70271029344568
0xd2b0853e328b3bdef16a526b2291a6e8a6897826dfca2d5d7a220f90ae1789f5,1736978440,1737583240,0.9,19.567221520405447
0x524d7f51ea46bdc8fc461b999eff7a8da146386e5a49528b31d0a41293f0fe13,1736281070,1736885870,0.5,-14.71976884127654
0x524d7f51ea46bdc8fc461b999eff7a8da146386e5a49528b31d0a41293f0fe13,1736281070,1736885870,0.75,-5.40708925392909
0x524d7f51ea46bdc8fc461b999eff7a8da146386e5a49528b31d0a41293f0fe13,1736281070,1736885870,0.9,-2.5660964420446386
0x8b698644c08b424f87709228caa0ee11af6a3a047d47032b0f45a7f971d15696,1734980015,1735584815,0.5,76.77083400473333
0x8b698644c08b424f87709228caa0ee11af6a3a047d47032b0f45a7f971d15696,1734980015,1735584815,0.75,39.075600814572354
0x8b698644c08b424f87709228caa0ee11af6a3a047d47032b0f45a7f971d15696,1734980015,1735584815,0.9,41.68888785784998
0x708e9b02a7c5c173aeefa353fc78cd5d2d1e6ea05163481276be2f580355b9e1,1733427067,1734031867,0.5,50.35438960746599
0x708e9b02a7c5c173aeefa353fc78cd5d2d1e6ea05163481276be2f580355b9e1,1733427067,1734031867,0.75,26.676761097612122
0x708e9b02a7c5c173aeefa353fc78cd5d2d1e6ea05163481276be2f580355b9e1,1733427067,1734031867,0.9,25.454379638370412
0x060949f5b000ee923a3478933274ed82130af924ffd0d774883f9f1b88622e9e,1729193653,1729798453,0.5,71.7042983077662
0x060949f5b000ee923a3478933274ed82130af924ffd0d774883f9f1b88622e9e,1729193653,1729798453,0.75,26.049474232032566
0x060949f5b000ee923a3478933274ed82130af924ffd0d774883f9f1b88622e9e,1729193653,1729798453,0.9,-2.693925842977728
""",encoding="utf-8")
for r in read('gitcoin_gaps.csv'):
    data.append(('Gitcoin',r['proposal'],int(r['start']),int(r['end']),float(r['cutoff']),float(r['gap'])))
assert len(set((d,p,c) for d,p,a,b,c,g in data))==378
rows=[['dao','proposal','checkpoint','prior_count','actual','prediction','error_zero','error_history']]
for d,p,a,b,c,g in data:
    h=[v for org,_,_,end,k,v in data if org==d and k==c and end<a]
    if h: rows.append([d,p,c,len(h),g,median(h),abs(g),abs(g-median(h))])
write('errors.csv',rows)
base={r['proposal']:r for r in read('history_0.75.csv')}
assert {r[1] for r in rows[1:] if r[0]!='Gitcoin' and r[2]==.75 and r[3]>=5}==set(base)
for d,p,c,n,g,f,z,l in rows[1:]:
    if c==.75 and p in base:
        assert max(abs(z-float(base[p]['zero'])),abs(l-float(base[p]['local'])))<1e-8
out=[['group','minimum','checkpoint','N','zero','history','gain','wins']]
for label,daos in [('Four',['Aave','Arbitrum','ENS','Uniswap']),('Without Arbitrum',['Aave','ENS','Uniswap']),('Gitcoin',['Gitcoin'])]:
    for k in [3,5,10]:
        for c in [.5,.75,.9]:
            s=[r for r in rows[1:] if r[0] in daos and r[2]==c and r[3]>=k]
            if s:
                z=mean(r[-2] for r in s); l=mean(r[-1] for r in s)
                out.append([label,k,c,len(s),z,l,z-l,sum(r[-1]<r[-2] for r in s)])
                print(label,k,c,len(s),round(z,2),round(l,2),round(z-l,2),out[-1][-1])
write('summary.csv',out)
gains=[z-l for d,p,c,n,g,f,z,l in rows[1:] if d=='Gitcoin' and n>=5 and c==.75]
assert len(gains)==8
loo=[(sum(gains)-x)/7 for x in gains]
print('Gitcoin range omitting one scored target, histories fixed:',min(loo),max(loo))
