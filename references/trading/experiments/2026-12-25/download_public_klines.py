"""Download only user-authorized public spot OHLCV files and verify checksums."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from itertools import product
import hashlib
import urllib.request
ROOT=Path(__file__).resolve().parent
MONTHS=['2025-12']+[f'2026-{i:02d}' for i in range(1,12)]
ASSETS=['BTCUSDT','ETHUSDT']
def get(pair):
    s,m=pair
    fname=f'{s}-5m-{m}.zip'
    u=f'https://data.binance.vision/data/spot/monthly/klines/{s}/5m/{fname}'
    p=ROOT/'data'/fname
    for suffix in ('','.CHECKSUM'):
        q=Path(str(p)+suffix)
        if not q.exists():
            with urllib.request.urlopen(u+suffix,timeout=45) as response:
                q.write_bytes(response.read())
    if hashlib.sha256(p.read_bytes()).hexdigest()!=Path(str(p)+'.CHECKSUM').read_text().split()[0]:
        raise ValueError(f'checksum mismatch: {p.name}')
    return p.name
if __name__=='__main__':
    (ROOT/'data').mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for result in pool.map(get,product(ASSETS,MONTHS)):
            print(result)
    (ROOT/'months.txt').write_text('\n'.join(MONTHS)+'\n')
