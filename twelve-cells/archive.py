"""Optional arithmetic-only replay. It trusts the archived interval answers."""
import hashlib
import struct
import sys
import gc
import json
from pathlib import Path
from functools import lru_cache

from check import Device, verify, load, require
from batch import frozen

def audit(z,cert,dest,fresh=False):
    # Values are indexed by the exact stream of device queries. Include
    # every key, in order, in the digest. No model data in this file.
    seq = hashlib.sha256()
    vals = bytearray()
    if fresh:
        device = Device()
    else:
        known = dest.read_bytes()
    @lru_cache(120000)
    def get(*key):
        seq.update(struct.pack('>13i',*key))
        i = len(vals)
        if fresh:
            x = device.upper(*key)
        else:
            x, = struct.unpack_from('>i',known,32+i)
        vals.extend(struct.pack('>i',x))
        return x
    answer = verify(z,cert,get)
    get.cache_clear()
    seq.update(vals)
    data = seq.digest()+vals
    if fresh:
        with dest.open('xb') as f:
            f.write(data)
    else:
        require(known==data,"query sequence or values changed")
    return answer,len(vals)//4

def main(directory,archive,fresh):
    rows = [json.loads(s) for s in (directory/'batch.jsonl').read_text().splitlines()]
    cells = frozen()
    require([p.stem for p in cells]==[r['cell'] for r in rows],"batch coverage")
    if fresh:
        archive.mkdir(exist_ok=False)
    for row,cell in zip(rows,cells):
        key = cell.stem
        path = directory/cell.name
        if row['status']=='UNKNOWN':
            require(not path.exists(),"unexpected proof")
            print(key,"UNKNOWN",flush=True)
            continue
        answer,n = audit(load(cell),load(path),archive/(key+'.bin'),fresh)
        require(all(row[k]==v for k,v in answer.items()) and row['queries']==n,"result")
        print(key,n,json.dumps(answer),flush=True)
        gc.collect()

if __name__=='__main__':
    if len(sys.argv)==1:
        main(Path('proofs'),Path('bounds'),False)
    elif sys.argv[1:]==['--tight']:
        main(Path('tight'),Path('tight-bounds'),False)
    elif len(sys.argv)==4 and sys.argv[1]=='build':
        main(Path(sys.argv[2]),Path(sys.argv[3]),True)
    else:
        sys.exit("Use no arguments or --tight for saved arithmetic, or build PROOFS NEW_BOUNDS for fresh intervals")
