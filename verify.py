from proof import *
import time,shutil
class Cover:
    def __init__(self):
        self.run=ct.CDLL(os.environ['BUILD']+'/cover.so').certify
        self.run.argtypes=[ct.POINTER(I),I,I,ct.POINTER(I)]
        self.total=0
    def test(self,k,limit,budget=20000):
        out=(I*3)()
        status=self.run((I*len(k))(*k),limit,budget,out)
        self.total+=out[0]
        need(status!=-1,k)
        if status==1:
            need(0<out[1]<=out[0] and out[2]<=limit)
            return list(out)
def proposal(case,r,w,dt,extra=0,kind="all"):
    p=Proof(case,r,hints(),kind=kind)
    p.run(w,dt,extra)
    u=Proof(case,r,p.cache.__getitem__,p.proposed(),kind=kind)
    g=u.run(w,dt,extra)
    need(p.rows==u.rows)
    return u,g
import gzip
def result(p,case):
    x,y,_,_=p.rows[-1][3]
    return [x,case[2]-y,min(case[2]-sum(s[3][:2]) for s in p.rows if s[0] in ('settle','forever'))]
def test(g):
    return g[0]<=300 and g[1]>=700 and g[2]>=0
def encode(record):
    return gzip.compress(json.dumps(record,separators=(',',':')).encode(),compresslevel=6,mtime=0)
def terminals(rows):
    """Validate the receipt format. Physical validity requires trusted
    enclosures or a new evaluation with Cover."""
    cache={}
    for row in rows:
        need(len(row)==17 and all(type(a)==int for a in row),'shape')
        *k,z,t,l,h=row
        a,b,p,j,s,q,d,D,g,G,f,F,pad=k
        need(0<=a<=b<=85 and p in (0,1) and 0<=j<=2 and s in (-1,1)
             and q in (0,1) and pad>=0,'terminal')
        need(all(-2**31<=u<=v<2**31 for u,v in [(d,D),(g,G),(f,F)]),'bias')
        # Each orientation has one root. Clipping to both coordinate
        # projections before splitting leaves both children feasible.
        tie=d<=F and f<=D
        need(2<=t<=30000 and t%2==0 and l==t//2+int(tie),'tree')
        need(-10**9<=h<=z<10**9 and tuple(k) not in cache,'receipt')
        cache[tuple(k)]=z
    return cache

def validate(obj,case,r,w,dt,extra,kind="all"):
    need(obj['key']==[identity,*case,r,w,dt,extra],'key')
    cache=terminals(obj['data'])
    p=Proof(case,r,cache.__getitem__,obj['plan'],kind=kind)
    p.run(w,dt,extra)
    need(p.rows==obj['rows'] and p.seed==obj['seed'] and len(cache)==len(p.cache),'trace')
    g=result(p,case)
    need(test(g) and g==obj['result'],'threshold',g)
    return p
def filename(case):return '-'.join(map(str,case))+'.json.gz'
def build(out,case,r,w,dt,extra,kind="all",record=None):
    t=time.monotonic()
    if record is None:
        p,_=proposal(case,r,w,dt,extra,kind)
    else:p=validate(record,case,r,w,dt,extra,kind)
    g=result(p,case)
    print(case,r,w,dt,extra,'levels, gap',g,flush=True)
    need(test(g),'threshold',g)
    c=Cover();data=[]
    for j,(k,z) in enumerate(p.cache.items()):
        if j%512==0:need(shutil.disk_usage('.').free>5e9 and time.monotonic()-t<590,'resource')
        b=c.test(k,z,25000)
        need(b,'unresolved',k,z)
        data.append([*k,z,*b])
    rec=dict(key=[identity,*case,r,w,dt,extra],data=data,seed=p.seed,rows=p.rows,plan=p.proposed(),result=g)
    validate(rec,case,r,w,dt,extra,kind)
    if out:(out/filename(case)).write_bytes(encode(rec))
    elapsed=time.monotonic()-t
    print('accepted',case,len(data),c.total,'boxes',round(elapsed,3),'s',flush=True)
    need(elapsed<600,'time')
