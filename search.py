"""Finite adversary. Directed endpoints, mixed interiors and coordinate search."""
from solve import *
import random,time,sys,json,hashlib
rng=random.Random(45261231)
lo=[.97,0,0,0,22,22]+[-.025]*24
hi=[1.03,85,.005,.005,25,25]+[.025]*24
count=0
def trial(a,b,mode,h=1.5):
    global count
    count+=1
    w,r=(500,b) if mode=='ratio' else (b,2)
    y=solve(a,w,r,h,100 if mode=='levels' else 140)
    if mode!='return':return min(y[9]-.7,.3-y[8])
    return y[7]-y[6]
def poles():
    for v in (.97,1.03):
        for t in (0,85):
            for c in (22,25):
                for d in (22,25):
                    a=hard(v,t)
                    a[4:6]=[c,d]
                    yield a
def corner():
    u=rng.random()
    return [(a+(b-a)*rng.random() if u<.33 else rng.choice((a,b))) for a,b in zip(lo,hi)]
def hunt(mode,L,U):
    
    def bisect(a,n=12):
        l,u=L,U
        for _ in range(n):
            m=(l+u)/2
            if trial(a,m,mode)>0:u=m
            else:l=m
        return (l+u)/2
    seed=max(poles(),key=lambda a:bisect(a))
    b=bisect(seed)
    print(mode,b,seed,flush=True)
    base=count
    # Independent randomized probes near and beyond the preliminary boundary.
    found=[]
    best=seed
    for i in range(300):
        if i%3==0:
            a=seed[:]
            for j in rng.sample(range(30),rng.randint(1,8)):a[j]=rng.choice((lo[j],hi[j]))
        else:a=corner()
        x=b if i%2==0 else rng.uniform(b,U)
        if trial(a,x,mode)<0:
            found.append(x)
            r=bisect(a)
            if (r-b)>0:b,best=r,a
    print('random',mode,len(found),b,flush=True)
    for step in range(3):
        b=bisect(best,15)
        score=trial(best,b,mode)
        for j in rng.sample(range(30),30):
            for y in (lo[j],hi[j],rng.uniform(lo[j],hi[j])):
                a=best[:];a[j]=y
                t=trial(a,b,mode)
                if t<score:score,best=t,a
        print(mode,step,b,best,flush=True)
    b=bisect(best,16)
    for j in range(60):
        x=rng.uniform(b,U)
        if trial(best,x,mode)<0:print('extra',mode,x,flush=True)
    print('end',count,b,flush=True)
    return best
if __name__=='__main__':
    t=time.monotonic()
    out={}
    for mode,l,u in [('levels',24,100),('return',24,75),('ratio',.5,1.)]:
        out[mode]=hunt(mode,l,u)
        Path(sys.argv[1]).write_text(json.dumps(out,indent=1)+'\n')
    print('elapsed',time.monotonic()-t)
