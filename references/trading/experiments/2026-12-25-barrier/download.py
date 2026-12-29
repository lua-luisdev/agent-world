"""Official ECB date-bounded downloads; no external datasets."""
import sys,subprocess,hashlib,json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).parent
PERIOD={'dev':('2010-01-01','2018-12-31'),'holdout':('2019-01-01','2021-11-30')}
ASSETS=('USD','GBP','JPY')
def main():
 phase=sys.argv[1];start,end=PERIOD[phase]
 if phase=='holdout':
  lock=json.loads((ROOT/'lock.json').read_text())
  for name,digest in lock['hashes'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
 (ROOT/'data').mkdir(exist_ok=True)
 def get(a):
  url=f'https://data-api.ecb.europa.eu/service/data/EXR/D.{a}.EUR.SP00.A?startPeriod={start}&endPeriod={end}&format=csvdata'
  p=ROOT/'data'/f'{a}-{phase}.csv'
  if not p.exists():
   subprocess.run(['curl','-fLsS','--retry','1','--max-time','40',url,'-o',str(p)],check=True)
  print(a,phase,'sha256',hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
 with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(get,ASSETS))
if __name__=='__main__':main()
