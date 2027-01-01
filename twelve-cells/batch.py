"""Run the frozen suite serially. Compilation and waiting precede the clock."""
import hashlib
import time
import os
import sys
import gc,shutil
import json
from pathlib import Path
from write import solve,available

def frozen():
    names = [Path('cells')/(c+'.json') for c in 'ABCDEFGHIJKL']
    actual = ''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n'
                     for p in [Path('BEFORE.md')]+names)
    if Path('FROZEN.sha256').read_text()!=actual:
        raise ValueError("frozen identity")
    return names

if __name__=="__main__":
    if len(sys.argv)!=2 and not (len(sys.argv)==3 and sys.argv[2]=="--tight"):
        sys.exit("Usage: python3 -B batch.py NEW_DIRECTORY [--tight]")
    directory = Path(sys.argv[1])
    directory.mkdir(exist_ok=False)
    for cell in frozen():
        gc.collect()
        while os.getenv("WAIT_SPARE") and (os.getloadavg()[0]>9 or shutil.disk_usage(".").free < 4_300_000_000):
            time.sleep(5)
        available()
        print("start",cell.stem,time.strftime('%FT%TZ',time.gmtime()),flush=True)
        record = dict(cell=cell.stem,**solve(cell,directory/cell.name,tight=len(sys.argv)==3))
        with (directory/'batch.jsonl').open('a') as f:
            print(json.dumps(record),file=f)
        print(json.dumps(record),flush=True)
