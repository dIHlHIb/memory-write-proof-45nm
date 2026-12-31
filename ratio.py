"""Moving upper charge comparison during a flat word pulse."""
from verify import *
class Pair(Proof):
    def setup(self,case,r,fn):
        self.T=case[:2]; self.V=case[2:]; self.r=r;self.cache={};self.fn=fn
        self.v,self.Vmax=self.V
        self.top=self.v+250
        self.G=[self.top,self.top,250,250]
        self.ie=100;self.W=self.V
        self.trace=[]
        return self
    def walls(self):
        self.W=(0,self.Vmax)
        for i in range(4):
            s=1 if i<2 else -1
            a=self.Vmax+5 if i<2 else 5;b=self.G[i]
            z=200*22000*(b-a)-self.device(i,a,a,s,1)-self.device(i,b,b,-s,1)
            need(z>0,'wall',i,z)
            rates=[]
            t=[-250,100,310,480,610,790,940,self.top]
            for lo,hi in zip(t,t[1:]):
                g=self.G[:]
                self.G[(i&1)^1]=hi;self.G[((i&1)^1)+2]=-lo
                rates.append(self.device(i,a,b,s,0))
                self.G=g
            need(max(rates)<=0,'wall rate',i,rates)
            self.trace.append([i,z,rates])
        self.W=self.V
    def ends(self,x,y):
        v=self.v
        self.G=[200,260,250,250]
        for i,k in enumerate((x,y)):
            h=self.G[i];l=70
            self.W=(0,self.Vmax)
            end=self.device(i,h,h,-1,1)
            ret=200*22000*(h-l)-self.device(i,l,l,1,1)-end
            rate=self.device(i,l,h,1,0)
            g=self.G;self.G=[x,y,-x,-y];self.W=self.V
            first=200*22000*(h-k)-self.device(i,k,k,1,1)-end
            self.G=g
            need(rate<=0 and first>0 and ret>0,'end',i,first,ret,rate)
            self.trace.append([i,first,ret,rate])
    def speed(self,i,k,t):
        self.G=[t,t,250,250]
        self.ie=550 if 490<=k<=720 or i==1 and k>=800 else 1800
        return -self.device(i,k,self.top,1,0)
    def move(self,x,y,u,v):
        need(0<=u<=x<=self.top and 0<=v<=y<=self.top and x+y>u+v)
        a=self.speed(0,u,y);b=self.speed(1,v,x)
        if min(a,b)<=0:return None
        # fF * mV = 1000 micro-fC. rates are 200 * micro-mA
        dx=x-u;dy=y-v
        f=200*10**6
        cap=44 if self.r<=80 else 47
        return [u,v,a,b,max((cap*dx+11*dy)*f//a,(cap*dy+11*dx)*f//b)+1]
    def path(self,plan=None):
        x=y=self.top
        rows=[]
        if plan!=None:
            for u,v in plan:
                row=self.move(x,y,u,v)
                need(row,'rate',x,y,u,v)
                rows.append(row)
                x,y=u,v
            return rows
        while x>75 or y>85:
            need(len(rows)<300,'loop',x,y)
            def largest(i,k,h,b,minimum):
                l=b
                while l<h:
                    m=(l+h)//2
                    if self.speed(i,m,k)>minimum:h=m
                    else:l=m+1
                return l
            # proposed descent for each coordinate before paying for cross charge
            a=largest(0,y,x,75,0);b=largest(1,x,y,85,0)
            dx=min(x-a,120);dy=min(y-b,120)
            def choices(d):
                return {0,d,max(1,d//2) if d else 0,d*4//5,d//4}
            options=[]
            for j in choices(dx):
                for k in choices(dy):
                    if not (j+k):continue
                    row=self.move(x,y,x-j,y-k)
                    if row:
                        # Leave little avoidable lag on the small coordinate.
                        score=(j+k+(0.6*min(j,dx*.75) if j<k else 0))/(row[-1]+500)
                        options.append((score,row))
            need(options,'stalled',x,y,dx,dy,len(rows),sum(z[-1] for z in rows))
            row=max(options)[1]
            rows.append(row);x,y=row[:2]
        return rows
    def check(self,plan):
        self.walls()
        rows=self.path(plan)
        x,y=rows[-1][:2]
        need(x<200 and y<260)
        self.ends(x,y)
        spent=sum(z[-1] for z in rows)
        return spent,rows
def pair(case,r,fn):
    return Pair.__new__(Pair).setup(case,r,fn)
def attempt(case,r):
    p=pair(case,r,hints())
    rows=p.path()
    q=pair(case,r,hints())
    total,_=q.check([z[:2] for z in rows])
    return q,total,rows
def refine(p,rows):
    steps=[];x=y=p.top
    for u,v,_,_,dt in rows:
        best=[rows[len(steps)]]
        for n in [2,3,4]:
            a,b=x,y
            cand=[]
            for j in range(1,n+1):
                s=x+(u-x)*j//n;t=y+(v-y)*j//n
                if (a,b)==(s,t):continue
                row=p.move(a,b,s,t)
                if row==None:break
                cand.append(row)
                a,b=s,t
            if (a,b)==(u,v) and sum(z[-1] for z in cand)<sum(z[-1] for z in best):best=cand
        steps.append(best)
        x,y=u,v
    return [row for group in steps for row in group]
def planned(case,r):
    p=pair(case,r,hints())
    rows=p.path()
    if sum(z[-1] for z in rows)>476000:rows=refine(p,rows)
    need(sum(z[-1] for z in rows)<=476000,'late',sum(z[-1] for z in rows))
    return [z[:2] for z in rows]
def compute_pair(case,r,fn,plan):
    need(50<=r<=80 and all(len(row)==2 and all(type(x)==int for x in row) for row in plan))
    p=pair(case,r,fn)
    t,z=p.check(plan)
    other=pair(case,80 if r<80 else 200,fn)
    _,extra=other.check(plan)
    t=sum(max(a[-1],b[-1]) for a,b in zip(z,extra))
    need(t<=476000,"timing",t)
    need(p.cache==other.cache)
    return p,[p.trace,other.trace,z,extra,t]
def validate_pair(case,r,obj):
    need(obj['key']==[identity,*case,r,80 if r<80 else 200,500000])
    cache=terminals(obj['data'])
    p,res=compute_pair(case,r,cache.__getitem__,obj['plan'])
    need(res==obj['results'] and p.cache==cache)
    return p
def build_pair(out,case,r,plan=None):
    t=time.monotonic()
    if plan is None:plan=planned(case,r)
    p,res=compute_pair(case,r,hints(),plan)
    c=Cover();data=[]
    for k,z in p.cache.items():
        b=c.test(k,z,30000)
        need(b,'unresolved',k,z)
        data.append([*k,z,*b])
    rec=dict(key=[identity,*case,r,80 if r<80 else 200,500000],data=data,plan=plan,results=res)
    validate_pair(case,r,rec)
    if out:(out/filename(case)).write_bytes(encode(rec))
    print('ratio',case,r,res[-1],len(data),c.total,round(time.monotonic()-t,3),flush=True)
def rcases():
    for a,b,pts in [(0,6,[970,980,990,1000,1010,1017,1024,1030]),
                     (6,15,[970,985,1000,1010,1020,1030]),
                     (15,28,[970,990,1005,1020,1030]),
                     (28,46,[970,990,1010,1030]),
                     (46,65,[970,1000,1030]),(65,85,[970,1000,1030])]:
        for c,d in zip(pts,pts[1:]):yield (a,b,c,d)

def uppercases():
    for a,b in [(0,35),(35,65),(65,85)]:
        for c in [970,990,1010]:yield (a,b,c,c+20)
