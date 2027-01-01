"""Cell in, checked proof or UNKNOWN out. Use a fresh output path."""
from pathlib import Path
import json
import sys
import time
import resource
import shutil

import check
from plan import Planner,Tight

def available():
    if shutil.disk_usage('.').free < 4_300_000_000:
        raise RuntimeError("disk guard")

def solve(cell,path,tight=False):
    start,cpu = time.monotonic(),time.process_time()
    try:
        available()
        z = check.deck(check.load(cell))
        if path.exists():
            raise ValueError("use a new output path")
        planner = (Tight if tight else Planner)(z)
        proof = planner.generate()
        planned = time.monotonic()
        temp = path.with_name(path.name+'.pending')
        with temp.open('x') as f:
            json.dump(proof,f,separators=(',',':'))
            f.write('\n')
        device = check.Device()
        answer = check.verify(check.load(cell),check.load(temp),device.call)
        temp.rename(path)
        answer.update(calls=planner.calls,queries=device.queries,visits=device.visits,
                      search_s=round(planned-start,5))
        device.call.cache_clear()
    except Exception as e:
        answer = dict(status="UNKNOWN",reason=str(e))
    seconds = time.monotonic()-start
    answer.update(elapsed_s=round(seconds,6),cpu_s=round(time.process_time()-cpu,6),
                  maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  scored=seconds<60 and (answer.get("within",False) or answer["status"]=="NO_WIDTH"))
    return answer

if __name__=="__main__":
    if len(sys.argv)!=3 and not (len(sys.argv)==4 and sys.argv[3]=="--tight"):
        sys.exit("Usage: python3 -B write.py CELL.json PROOF.json [--tight]")
    result = solve(*map(Path,sys.argv[1:3]), tight=len(sys.argv)==4)
    print(json.dumps(result))
    if result["status"]=="UNKNOWN":
        sys.exit(1)
