"""A legal point where every continuing solution misses the specified goal."""
from verify import *
failures={'late':(85,970,200,46000,250,0),
          'back':(85,970,200,27000,500,70000),
          'weak':(0,1030,59,24000,1000,60000)}
def counter(key,fn,plan=None):
    t,v,r,w,dt,extra=failures[key]
    p=Proof((t,t,v,v),r,fn,plan=plan,kind='loss')
    vertex=[]
    if key!='weak':
        res=p.run(w,dt,extra)
    else:
        for u in range(0,24000,dt):
            p.step((v*u//24000,ceil(v*(u+dt),24000)),dt,'rise',1800)
        p.W=p.V;p.ie=100
        box=[1150,1150,-490,-795]
        points=[1010,1020,-610,-935]
        need(all(x<=y for x,y in zip(p.G,points)))
        # At each charge contact, the other voltage is bounded by the
        # corresponding corner, for as long as both voltage guards hold.
        k=[]
        for i,h in enumerate(box):
            a=points[i]
            p.G=box[:];p.G[i^1]=points[i^1]
            rate=p.device(i,a,h,1 if i<2 else -1,0)
            p.G=points[:2]+[-x for x in points[:2]] if i<2 else [-x for x in points[2:]]+points[2:]
            z=p.charge(i,a,a,True)
            p.G=box[:]
            margin=p.charge(i,h,h,False)-z
            need(rate<0 and margin>0,'weak vertex',i,rate,margin)
            vertex.append([i,z,rate,margin])
            k.append(z)
        p.K=k
        for u in range(24000,0,-dt):
            p.step((v*(u-dt)//24000,ceil(v*u,24000)),dt,'fall',1500)
        p.fall=p.G[:]
        for u in range(0,extra,dt):p.step((0,0),dt,'settle',1300)
        p.step((0,0),None,'forever',350)
        g=p.rows[-1][3]
        res=(-g[2],v+g[3])
    need(plan==None or plan==p.proposed())
    need(v+p.fall[3]<700,'miss',p.fall)
    if extra:need(res[0]>=700 and res[1]<=300,'not returned',res)
    return p,[p.seed,p.rows,vertex,p.fall,list(res)]
def validate_loss(key,obj):
    need(obj['key']==[identity,key,*failures[key]])
    cache=terminals(obj['data'])
    p,res=counter(key,cache.__getitem__,obj['plan'])
    need(res==obj['results'] and p.cache==cache)
    return p
def build_loss(out,key):
    t=time.monotonic()
    q,_=counter(key,hints())
    p,res=counter(key,q.cache.__getitem__,q.proposed())
    c=Cover();data=[]
    for k,z in p.cache.items():
        b=c.test(k,z,30000)
        need(b,'unresolved',k,z)
        data.append([*k,z,*b])
    rec=dict(key=[identity,key,*failures[key]],data=data,plan=p.proposed(),results=res)
    validate_loss(key,rec)
    if out:(out/(key+'.json.gz')).write_bytes(encode(rec))
    print(key,res[-2:],len(data),c.total,round(time.monotonic()-t,3),flush=True)
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
    for k in sys.argv[2:] or failures:
        try:build_loss(out,k)
        except ValueError as e:print(k,'unknown',e,flush=True)
