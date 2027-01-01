"""Show the four inequalities in each one-step proof from the trusted archive."""
import struct
from pathlib import Path
from archive import audit
from check import require, load

def show(name):
    deck = load("cells/"+name+".json")
    cert = load("proofs/"+name+".json")
    file = Path("bounds/"+name+".bin")
    result,n = audit(deck,cert,file)
    require(n==100 and cert[1]=="trap","one-step archive")
    v,t,_,plan = cert[2]
    (g,e,m,projection), = plan[4]
    require(all(m[i]>-g[i^2] and e[i]<g[i] and projection[i]==g[i^1] for i in range(4)),"format")
    w = [deck[k] for k in ("pd","pu","pd","pu","ax")]
    c = 1000*deck["load"][1]
    # Each signed device sum uses all four inverter groups and one access.
    # No shift subdivision, cache hits or conditional projections on these rows.
    rows = struct.iter_unpack(">5i",file.read_bytes()[32:])
    def take():
        return sum(x*y for x,y in zip(next(rows),w))
    launch = [c*u+take() for u in (v,v,-v,-v)]
    print(name,"at",v,"mV",t,"C","/ X>=",result["miss_mV"][0],"Y<=",result["miss_mV"][1])
    print("face cut rate seed cutQ wall_gap exit_gap")
    rates = []
    for i in range(4):
        rates.append((take(),c*m[i]+take()))
    for i,(r,b) in enumerate(rates):
        ceiling = max(launch[i],b)
        wall = c*g[i]-take()-ceiling
        end = c*e[i]-take()-ceiling
        require(r<=0 and wall>0 and end>0, "invariance")
        print(("x","y","-x","-y")[i],m[i],r,launch[i],b,wall,end)
    require(next(rows,None) is None, "extra record")

if __name__=="__main__":
    for name in "JKL":
        show(name)
