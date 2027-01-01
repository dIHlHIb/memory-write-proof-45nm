"""Mutate real proofs and synthesize incompatible claims. Use the fresh checker."""
from copy import deepcopy
import sys
from pathlib import Path
from check import Device,verify,trajectory,load,require
from plan import Planner

def leaves(node):
    if node[0]=="write":
        yield node
    else:
        for child in node[2]:
            yield from leaves(child)

def refuse(label,test):
    try:
        test()
    except ValueError as e:
        print("REJECT",label,"|",str(e),flush=True)
        return
    raise RuntimeError("accepted "+label)

def attack(root):
    pair = weak = None
    for path in sorted(root.glob('*.json')):
        cert = load(path)
        if cert[1]=='pair' and pair is None:
            pair = path
        if cert[1] in ('blocked','trap') and weak is None:
            weak = path
    require(pair is not None and weak is not None,"need examples of both kinds")
    good = load(pair)
    d = Device()
    z = load('cells/'+pair.name)
    ok = verify(z,good,d.call)
    print("genuine",pair.name,ok,flush=True)
    def trial(title,fn):
        fake = deepcopy(good)
        fn(fake)
        refuse(title,lambda:verify(z,fake,d.call))
    def setat(arr,i,y):
        arr[i]=y
    def write(r):
        return next(leaves(r[3]))
    def path(r):
        return write(r)[2][4]
    trial("different access",lambda r:setat(r[0],"ax",r[0]["ax"]+1))
    trial("outside box",lambda r:setat(r[2],0,z["supply"][0]-1))
    trial("boolean instead of fs",lambda r:setat(r[2],2,True))
    trial("invalid tail tolerance",lambda r:setat(write(r)[2],3,-1))
    trial("claim a width at the proved miss",lambda r:setat(write(r),1,r[2][2]))
    trial("alter pulse by one step",lambda r:setat(write(r),1,write(r)[1]-write(r)[2][0]))
    trial("miss without complete fall",lambda r:r[2][3][4].pop())
    trial("remove unbounded reuse",lambda r:path(r).pop())
    trial("remove arbitrary high",lambda r:path(r).pop(-2-(z['fall']*1000+write(r)[2][0]-1)//write(r)[2][0]))
    trial("inject fake terminal bound",lambda r:r.append(-100000000))
    trial("pinch initial guard",lambda r:setat(path(r)[0][0],0,100))
    trial("charge-incompatible exit",lambda r:setat(path(r)[0][1],0,-path(r)[0][1][2]))
    trial("unsupported projection",lambda r:setat(path(r)[0][3],0,-path(r)[0][0][3]))
    if good[3][0]!="write":
        trial("lose upper partition",lambda r:r[3][2].pop())
        trial("move split outside",lambda r:setat(r[3],1,2000))
        trial("relabel subbox as whole",lambda r:setat(r,3,r[3][2][0]))
    p = Planner(z)
    v,t,l,miss = good[2]
    point = [v,v,t,t]
    # Generate a complete, well-clocked trajectory at a known passing width.
    u = ok["U_fs"]
    pair0,fake = p.attempt(point,"miss",u,miss[:4])
    require(fake is not None,"could not synthesize false miss")
    trial("well-clocked miss at proved U",lambda r:setat(r,2,[v,t,u,fake]))
    # Stronger than checking just an illegal L>=U. Exercise the write
    # inequality itself at a proved miss, including the retention interval.
    cfg = write(good)[2][:4]
    _,false_write = p.attempt(point,"write",l,cfg)
    if false_write:
        refuse("well-clocked write at proved L",
               lambda:trajectory(z,d.call,point,"write",l,false_write))
    else:
        refuse("false write with miss steps",lambda:trajectory(z,d.call,point,"write",l,miss))
    w = load(weak)
    cell = load('cells/'+weak.name)
    print("genuine",weak.name,verify(cell,w,d.call),flush=True)
    broken = deepcopy(w)
    broken[2][3][4].pop()
    refuse("missing all-width step",lambda:verify(cell,broken,d.call))
    forged = deepcopy(w)
    forged[0] = z
    forged[2][:2] = [z['supply'][1],z['temp'][0]]
    refuse("all-width obstruction on writable cell",lambda:verify(z,forged,d.call))
    print("All attempted forgeries refused",flush=True)

if __name__=="__main__":
    attack(Path(sys.argv[1]))
