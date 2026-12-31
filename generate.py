"""Serial regeneration of the interval receipts. The output goes outside public."""
from ratio import *
from loss import build_loss,failures
fast=[((a,b,c,d),1000) for a,b,pts in [(70,85,[970,985,1005,1030]),(50,70,[970,990,1010,1030]),(0,50,[970,1000,1030])] for c,d in zip(pts,pts[1:])]
strict=[((75,85,970,980),500),((75,85,980,995),500),((60,75,970,985),750),((60,85,995,1010),1000),((60,85,1010,1030),1000),((60,75,985,995),1000),((40,60,970,990),1000),((40,60,990,1010),1000),((40,60,1010,1030),1000),((0,40,970,1000),1000),((0,40,1000,1030),1000)]
groups=['write','flip','ratio','upper','loss']
def generate(out,group):
    t=time.monotonic()
    need(group in groups)
    out=out/group
    out.mkdir(exist_ok=True,parents=True)
    if group=='write':
        for c,dt in strict:build(out,c,200,59000,dt,0,'tight')
    elif group=='flip':
        for c,dt in fast:build(out,c,200,44000,dt,45000)
    elif group=='loss':
        for k in failures:build_loss(out,k)
    else:
        for c in (rcases() if group=='ratio' else uppercases()):
            build_pair(out,c,64 if group=='ratio' else 80)
    total=time.monotonic()-t
    print('complete',group,round(total,3),'s',flush=True)
    need(total<600,'time')
if __name__=='__main__':
    for group in sys.argv[2:] or groups:generate(Path(sys.argv[1]),group)
