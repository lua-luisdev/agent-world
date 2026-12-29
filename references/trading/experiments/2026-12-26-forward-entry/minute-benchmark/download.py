import hashlib,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
p=Path(__file__).parent
m=json.loads((p/'manifest.json').read_text())
def get(row):
    out=p/'data'/f"{row['date']}.parquet"
    if not out.exists():
        url=f"https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir/resolve/{m['revision']}/{row['path']}"
        subprocess.run(['curl','-fLsS','--max-time','100',url,'-o',str(out)],check=True)
    if out.stat().st_size!=row['bytes'] or hashlib.sha256(out.read_bytes()).hexdigest()!=row['sha256']:
        raise ValueError('publisher digest mismatch')
    print(row['date'],'verified',flush=True)
if __name__=='__main__':
    phases=sys.argv[1:]
    if any(s.startswith('test') for s in phases):
        subprocess.run(['sha256sum','-c','lock.sha256'],cwd=p,check=True)
    with ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(get,[x for phase in phases for x in m['periods'][phase]]))
