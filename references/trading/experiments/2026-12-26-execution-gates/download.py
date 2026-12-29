import hashlib,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).parent
def get(a):
    target=P/'data'/f'{a}-test.csv'
    url=f'https://data-api.ecb.europa.eu/service/data/EXR/D.{a}.EUR.SP00.A?startPeriod=2022-01-01&endPeriod=2025-12-31&format=csvdata'
    subprocess.run(['curl','-fLsS','--max-time','45',url,'-o',str(target)],check=True)
    print(a,hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    assert (P/'lock.sha256').exists()
    subprocess.run(['sha256sum','-c','lock.sha256'],cwd=P,check=True)
    with ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(get,['USD','GBP','JPY']))
