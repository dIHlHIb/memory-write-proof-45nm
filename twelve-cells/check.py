"""Check a write proof from scratch. No generator code, device samples or saved bounds needed."""
import ctypes as C
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def obj(items):
    require(len(dict(items)) == len(items), "duplicate field")
    return dict(items)

def load(path):
    require(Path(path).stat().st_size < 8_000_000, "file size")
    return json.loads(Path(path).read_bytes(), object_pairs_hook=obj)

def integer(x, a, b):
    require(type(x) is int and a <= x <= b, "integer range")
    return x

def vector(row, n):
    require(type(row) is list and len(row) == n, "vector length")
    return row

def deck(z):
    require(type(z) is dict and set(z) == set("pd pu ax rise fall supply temp load shift".split()), "cell")
    for k in ["pd","pu","ax"]:
        integer(z[k], 1, 32)
    for k in ["rise","fall"]:
        integer(z[k], 1, 200)
    for k,a,b in [("temp",0,85), ("shift",-60,60), ("supply",850,1100), ("load",5,150)]:
        l,h = vector(z[k],2)
        integer(h,integer(l,a,b),b)
    return z

def ceil(x,d):
    return -((-x)//d)

class Device:
    def __init__(self):
        lib = C.CDLL(str(Path(os.environ["BUILD"]).resolve()/"oracle.so"))
        lib.cold.restype = None
        lib.cold()
        self.f = lib.upper
        self.f.argtypes = [C.POINTER(C.c_int)] + [C.c_int]*5 + [C.POINTER(C.c_int)]
        self.visits = self.queries = 0
        self.call = lru_cache(120000)(self.upper)

    def upper(self,t,T,p,j,s,q,d,D,g,G,b,B,pad):
        require(-2000 <= d <= D <= 2500 and -2000 <= b <= B <= 2500
                and -2000 <= g <= G <= 2500, "device domain")
        val = C.c_int()
        count = self.f((C.c_int*8)(t,T,d,D,g,G,b,B),p,j,s,q,pad,C.byref(val))
        require(count > 0, "interval subdivision")
        self.queries += 1
        self.visits += count
        return val.value

def trajectory(z, call, region, kind, width, plan):
    v,V,t,T = region
    bad = kind != "write"
    dt,parts,qp,ip,steps = vector(plan,5)
    integer(dt,50,10000)
    integer(parts,1,8)
    integer(qp,20,30000)
    integer(ip,20,20000)
    require(type(steps) is list, "steps")
    n,p,a = z["pd"],z["pu"],z["ax"]
    ports = [(0,"XY0",n),(1,"XYV",p),(0,"YX0",n),(1,"YXV",p),
             (0,"0WX",a),(0,"VWY",a)]
    load = z["load"][1:] if bad else z["load"]
    shift = z["shift"]
    def mirror(pair):
        return v-pair[1], V-pair[0]

    def total(i,box,q,direction=1):
        x,y = (-box[2],box[0]),(-box[3],box[1])
        volts = [{"0":(0,0),"V":(v,V),"X":x,"Y":mirror(y),"W":word},
                 {"V":(0,0),"X":mirror(x),"Y":y}]
        result = 0
        node = "XY"[i%2]
        for pm,names,mult in ports:
            if node not in names:
                continue
            pin = names.index(node)
            s = direction * (1 if i in (0,3) else -1) * (1-2*pm)
            d,g,b = (volts[pm][k] for k in names)
            if reuse and pin == 2:
                d = 0,V
            l,h = shift
            if bad:
                l = h = shift[int(names[0]=="Y")]
            if pm:
                l,h = -h,-l
            m = parts if q and l<h else 1
            c = s * (-180,550,-200)[pin] if m>1 else 0
            pad = qp if q else 7 if pin==1 else min(350,ip) if duration is None else ip
            def bound(u,w):
                return call(t,T,pm,pin,s,q,*d,g[0]+u,g[1]+w,*b,pad) - min(c*u,c*w)
            edges = [l+(h-l)*k//m for k in range(m+1)]
            result += mult * max(bound(u,w) for u,w in zip(edges,edges[1:]))
        return result

    # A pair bounds a single affine function of this node's fixed C.
    # Keep charge in nano-fC. One micro-mA times one fs is one nano-fC.
    def charge(i,box,up):
        sign = 1 if up else -1
        u = box[i] if up else -box[i^2]
        devices = sign*total(i,box,1,sign)
        return [(1000*c*u+devices)*1000 for c in load]

    def excludes(i,box,budget):
        return all(a>b for a,b in zip(charge(i,box,False),budget))

    def clock():
        if kind == "trap":
            yield None,(0,V),False
            return
        rise,fall = z["rise"]*1000,z["fall"]*1000
        for r in range(0,rise,dt):
            h = min(r+dt,rise)
            yield h-r,(v*r//rise,ceil(V*h,rise)),False
        for r in range(rise,width,dt):
            yield min(width-r,dt),(v,V),False
        if kind != "miss":
            yield None,(v,V),False
        for r in range(fall,0,-dt):
            h = max(r-dt,0)
            yield r-h,(v*h//fall,ceil(V*r,fall)),False
        if kind == "write":
            yield None,(0,0),True

    word,reuse,duration = (0,0),False,0
    x = [V,V,-v,-v] if bad else [V,V,5-v,5-v]
    k = [charge(i,x,True) for i in range(4)]
    for row,(duration,word,reuse) in zip(steps,clock(),strict=True):
        guard,end,cut,proj = vector(row,4)
        for vec in [guard,end,cut,proj]:
            for value in vector(vec,4):
                integer(value,-1500,1500)
        nxt = []
        for i in range(4):
            j = i^1
            l,h,m = -guard[i^2],guard[i],cut[i]
            require(x[i]<=h and l<=m<=h and l<=end[i]<=h and -end[i^2]<=end[i], "box")
            require(-guard[j^2]<=proj[i]<=guard[j], "projection interval")
            rate_box = guard.copy()
            rate_box[i^2],rate_box[j] = -m,proj[i]
            rate = total(i,rate_box,0)
            if duration is None:
                require(rate<=0, "outward infinite rate")
                cost = 0
            else:
                cost = rate*duration
            upper = [a+cost for a in k[i]]
            if m>l:
                under = guard.copy()
                under[i] = m
                zcut = charge(i,under,True)
                upper = [max(a,b+max(cost,0)) for a,b in zip(upper,zcut)]
            nxt.append(upper)
        peak = [[max(a,b)+1 for a,b in zip(row,exitrow)] for row,exitrow in zip(k,nxt)]
        for i in range(4):
            j = i^1
            if proj[i]<guard[j]:
                strip = guard.copy()
                strip[i^2],strip[j^2] = -cut[i],-proj[i]
                require(excludes(j,strip,peak[j]), "projection")
            face = guard.copy()
            face[i^2] = -guard[i]
            require(excludes(i,face,peak[i]), "contact")
            if end[i]<guard[i]:
                face[i^2] = -end[i]
                require(excludes(i,face,nxt[i]), "exit")
        x,k = end,nxt
    if bad:
        require(-x[2]>=300 or V+x[3]<=700, "no certified miss")
        return [-x[2],V+x[3]]
    require(guard[0]<=300 and v-guard[1]>=700, "retention")
    return [guard[0],v-guard[1]]

def verify(z,proof,call):
    deck(z)
    model,claim,loss,tree = vector(proof,4)
    require(deck(model)==z, "wrong deck")
    v,t,lower,path = vector(loss,4)
    integer(v,*z["supply"])
    integer(t,*z["temp"])
    start = z["rise"]*1000
    if claim in ("trap","blocked"):
        require(tree is None and lower is None, "obstruction format")
        witness = trajectory(z,call,(v,v,t,t),claim,start,path)
        return dict(status="NO_WIDTH",point=[v,t],miss_mV=witness)
    require(claim=="pair", "claim")
    integer(lower,start,10000000)
    witness = trajectory(z,call,(v,v,t,t),"miss",lower,path)
    def prove(node,region):
        tag,u,body = vector(node,3)
        if tag=="write":
            integer(u,lower+1,10000000)
            x,y = trajectory(z,call,region,tag,u,body)
            return u,x,y,1
        require(tag in ("V","T"), "cover")
        k = 0 if tag=="V" else 2
        integer(u,region[k]+1,region[k+1]-1)
        left,right = vector(body,2)
        r,s = region.copy(),region.copy()
        r[k+1],s[k] = u,u
        a,b,c,d = prove(left,r)
        e,f,g,h = prove(right,s)
        return max(a,e),max(b,f),min(c,g),d+h
    high,x,y,count = prove(tree,z["supply"]+z["temp"])
    return dict(status="PAIR",point=[v,t],miss_mV=witness,L_fs=lower,U_fs=high,
                hold_mV=[x,y],regions=count,within=5*high<=8*lower)

if __name__ == "__main__":
    try:
        _,cell,cert = sys.argv
        device = Device()
        print(json.dumps(verify(load(cell),load(cert),device.call)))
    except Exception as e:
        sys.exit("REJECT "+str(e))
