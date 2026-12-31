"""Recheck the failure boundaries across step sizes and independent equations."""
from solve import *
import json,sys,time
def experiment():
    cases=json.loads(Path("adversary.json").read_text())
    records=[]
    for mode,probes in [('levels',[48.318,48.319]),('return',[30.191,30.192]),
                        ('ratio',[.60027,.60028,.60,.50])]:
        a=cases[mode]
        for x in probes:
            w,r=(500,x) if mode=='ratio' else (x,2)
            post=0 if mode=='levels' else 320 if mode=='return' else 150
            for m in (0,1):
                for h in ([.125,.0625,.03125] if mode!='ratio' else [.25,.125]):
                    y=solve(a,w,r,h,post,m)
                    print(mode,x,m,h,*[round(v*1000,6) for v in y[4:8]],flush=True)
                    records.append([mode,x,m,h,post,y])
    return records
if __name__=='__main__':
    start=time.monotonic()
    Path(sys.argv[1]).write_text(json.dumps(experiment(),indent=1)+'\n')
    print('seconds',time.monotonic()-start)
