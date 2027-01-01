"""Seek discrepancies with a second implementation. Numerical, never a proof."""
from check import load,deck,require,Path,os,C
import random,sys
D = C.c_double
build = Path(os.environ['BUILD']).resolve()
run = C.CDLL(str(build/'challenge.so')).challenge
run.argtypes = [C.c_char_p]+[C.c_int]*3+[C.POINTER(D)]+[D]*4+[C.POINTER(D)]

def simulate(z,x,w,h):
    out = (D*4)()
    n,p,a = z['pd'],z['pu'],z['ax']
    require(len(x)==6+2*(n+p+a), "finger count")
    ok = run(bytes(build/'equivalent.pm'),n,p,a,(D*len(x))(*x),z['rise'],z['fall'],w,h,out)
    require(ok, "RK4 failure")
    return [t*1000 for t in out]

def checks(key,root):
    z = deck(load('cells/'+key+'.json'))
    d,kind,(v,t,l,_),tree = load(root/(key+'.json'))
    require(z==deck(d),"mismatch")
    n,a = z['pd']+z['pu'],z['ax']
    lo,hi = [x/1000 for x in z['shift']]
    hard = [v/1000,t,0,0]+z['load'][1:]*2+[lo]*n+[hi]*n+[lo]*(2*a)
    def trial(x,w,h,write):
        r = simulate(z,x,w,h)
        if write:
            require(r[2]<300 and r[3]>700, ("simulated write failure",key,w,x,r))
        else:
            require(r[0]>=300 or r[1]<=700, ("simulated counterexample to miss",key,w,x,r))
        return r
    for w in ([l/1000] if tree else [z['rise'],100,500]):
        a1 = trial(hard,w,.25,False)
        a2 = trial(hard,w,.125,False)
        print(key,"miss",w,"shutdown",*[round(r,5) for r in a2[:2]],
              "max change on halving",round(max(abs(x-y) for x,y in zip(a1[:2],a2[:2])),7),flush=True)
    if tree:
        def width(node):
            return node[1] if node[0]=='write' else max(map(width,node[2]))
        u = width(tree)/1000
        rng = random.Random(103+ord(key))
        obs = [trial(hard,u,.125,True)]
        for j in range(16):
            pick = rng.choice if j%2==0 else lambda b:rng.uniform(*b)
            params = [pick(z["supply"])/1000,pick(z["temp"]),pick([0,.005]),pick([0,.005]),
                      pick(z["load"]),pick(z["load"])] + [pick([lo,hi]) for _ in range(2*(n+a))]
            obs.append(trial(params,u+(rng.random()*50 if j%3==0 else 0),.5,True))
        print(key,"write",u,"corner",*[round(r,4) for r in obs[0][:2]],"17 trials through +104 ps",
              round(max(r[2] for r in obs),4),round(min(r[3] for r in obs),4),flush=True)

if __name__ == "__main__":
    for path in sorted(Path(sys.argv[1]).glob('*.json')):
        checks(path.stem,path.parent)
