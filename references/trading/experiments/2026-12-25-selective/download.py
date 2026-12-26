from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import subprocess, hashlib
ROOT=Path(__file__).resolve().parent
MONTHS=['2021-12']+[f'2022-{i:02d}' for i in range(1,12)]
ASSETS=['BTCUSDT','ETHUSDT']
def get(pair):
    s,m=pair; f=f'{s}-5m-{m}.zip'; u=f'https://data.binance.vision/data/spot/monthly/klines/{s}/5m/{f}'; p=ROOT/'data'/f
    for suffix in ('','.CHECKSUM'):
        q=Path(str(p)+suffix)
        if not q.exists():
            subprocess.run(['curl','-fLsS','--max-time','40','--retry','1',u+suffix,'-o',str(q)],check=True)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==Path(str(p)+'.CHECKSUM').read_text().split()[0]
    return f
if __name__=='__main__':
    import sys
    MONTHS=MONTHS[:9] if sys.argv[1]=='dev' else MONTHS[9:]
    (ROOT/'data').mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for f in pool.map(get,product(ASSETS,MONTHS)):print(f,flush=True)
