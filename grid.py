"""Width search by the specified proposal in the limiting band."""
from verify import *
c=(75,85,970,980)
def seek(w):
    p=Proof(c,200,hints(),kind='tight')
    base=json.loads(gzip.decompress((Path('evidence/write')/filename(c)).read_bytes()))
    # Every width uses the very same rise and initial high steps.
    p.plan=base['plan']
    for u in range(0,24000,500):
        p.step((970*u//24000,ceil(980*(u+500),24000)),500,'rise',1800)
    for u in range(24000,w,500):p.step(p.V,500,'write',1800)
    p.plan=None
    p.step(p.V,None,'extend',350)
    for u in range(24000,0,-500):
        p.step((970*(u-500)//24000,ceil(980*u,24000)),500,'fall',1500)
    p.step((0,0),None,'forever',350)
    print(w,result(p,c),flush=True)
if __name__=='__main__':
    for w in range(59000,46000,-1000):
        try:seek(w)
        except ValueError as e:print(w,'unknown',str(e)[:100],flush=True)
