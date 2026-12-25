import zipfile,json,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='8af968e74f66069eff64fc38b0618e556e8f724d2b4c26ec8b14b7fbf7377faa'
z=zipfile.ZipFile(src)
polls=[p for n in z.namelist() if n.endswith('json') for p in json.loads(z.read(n))['poll_list']]
def select(k):
    return sorted([p for p in polls if p['end']>=1672531200 and len(p['choices'])==k and p['state']=='closed'], key=lambda p:-p['end'])
sample=select(2)+select(3)[:10]
