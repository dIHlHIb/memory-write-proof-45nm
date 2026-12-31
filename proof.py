"""Exact four-face charge comparison. All trial cuts and faces are untrusted."""
import json,hashlib,ctypes as ct,os,sys
from pathlib import Path
def need(test,*info):
    if not test:raise ValueError(info)
raw=Path("cell.json").read_bytes()
deck=json.loads(raw)
identity=hashlib.sha256(raw).hexdigest()
need(identity=="cfb783e2731b1aba9e7b36d0106535ea8ee6bdd7395c61980b59b6ee954a7740")
def ceil(x,d):return -((-x)//d)
def minus(x):return -x[1],-x[0]
def ref(v,x):return v[0]-x[1],v[1]-x[0]
I=ct.c_int
def hints():
    f=ct.CDLL(os.environ['BUILD']+'/hints.so').guess
    f.argtypes=[I]*6+[ct.POINTER(I)]
    def request(k):
        a,b,p,j,s,q,*bias,eps=k
        r=f(a,b,p,j,s,q,(I*6)(*bias))
        need(abs(r)<1e9,k)
        return r+eps
    return request

class Proof:
    def __init__(self,case,r,fn,plan=None,verbose=False,kind="all"):
        self.kind=kind
        a,b,v,V=case
        self.T=(a,b);self.V=(v,V);self.r=r
        self.fn=fn;self.cache={};self.plan=plan;self.rows=[]
        self.debug=verbose
        self.W=(0,0)
        self.G=[V,V,-v,-v] if kind=="loss" else [V,V,5-v,5-v]
        self.K=[self.charge(i,*self.span(i),True) for i in range(4)]
        self.seed=self.K[:]
    def span(self,i):return -self.G[i^2],self.G[i]
    def fetch(self,key):
        if key not in self.cache:
            t=self.fn(key)
            need(type(t)==int and abs(t)<10**9,'bound',key)
            self.cache[key]=t
        return self.cache[key]
    def device(self,i,l,h,sign,q):
        # x = X, y = V - Y. sign is relative to the positive coordinate.
        node=i&1
        R=[self.span(0),self.span(1)]
        R[node]=(l,h) if i<2 else (-h,-l)
        need(l<=h,'span',i,l,h)
        pins={'0':(0,0),'V':self.V,'W':self.W,'X':R[0],'Y':ref(self.V,R[1])}
        total=0
        for typ,d,g,s,m in deck['DGS']:
            names=(d,g,s)
            z='XY'[node]
            if z not in names:continue
            j=names.index(z);p=int(typ=='p')
            def pin(u):
                if not p:return pins[u]
                if u=='Y':return R[1]
                if u=='V':return 0,0
                return ref(self.V,pins[u])
            a,b,c=map(pin,names)
            if g=="W" and getattr(self,"reuse",False):a=0,self.V[1]
            pol=sign*(-1 if p!=node else 1)
            eps=4500 if q else 7 if j==1 else self.ie
            l,h=-25,25
            if getattr(self,'kind',None)=='loss':
                l=h=(25 if d=='Y' else -25)*(1-2*p)
                eps=500 if q else min(eps,250)
            if getattr(self,'kind',None)=='tight' and q:
                weight=(-180,550,-200)[j]*pol
                ends=(-25,-15,-5,5,15,25) if j==1 else (-25,-8,8,25)
                u=max(self.fetch((*self.T,p,j,pol,q,*a,b[0]+f,b[1]+t,*c,2300))
                      -weight*(f if weight>0 else t) for f,t in zip(ends,ends[1:]))
            else:
                if getattr(self,'kind',None)=='tight':eps=min(eps,850)
                u=self.fetch((*self.T,p,j,pol,q,*a,b[0]+l,b[1]+h,*c,eps))
            scale=self.r if g=='W' else 200
            if getattr(self,'kind',None)=='loss' and scale==59 and u<0:scale=50
            total+=m*scale*u
        return total
    def norm(self,y,d,upper,i):
        # Signed total normalized to 34 fF, using the same C at all levels.
        b=12 if i%2==0 else (15 if self.kind=="tight" else 9)
        a=d-200*1000*b*y
        c=(22 if (a>=0)==upper and getattr(self,"kind",None)!="loss" else 25)+b
        return 34000*y+(ceil(34*a,200*c) if upper else 34*a//(200*c))
    def charge(self,i,l,h,upper):
        s=1 if i<2 else -1
        z=1 if upper else -1
        d=z*self.device(i,l,h,s*z,1)+s*200*(3000000 if i%2==0 else (9600000 if self.kind=="tight" else 5500000))
        return self.norm(h if upper else l,d,upper,i)
    def bound(self,i,d,m,cut=None):
        l,h=self.span(i)
        need(l<=m<=h,'bad cut',i,m,l,h)
        z=self.charge(i,l,m,True) if l<m else None
        j=i^1
        prev=self.G[j]
        if cut!=None:
            need(i<2 and -self.G[j^2]<=cut<=prev,'projection',cut)
            self.G[j]=cut
        r=self.norm(0,self.device(i,m,h,1 if i<2 else -1,0),True,i)
        self.G[j]=prev
        k=self.K[i]
        if d is None:
            n=max(k,z) if z!=None else k
        else:
            cost=ceil(r*d,1000)
            n=max(k+cost,z+max(0,cost)) if z!=None else k+cost
        return [m,r,z,cut,n]
    def project(self,i,m,c):
        j=i^1
        a,b=self.span(j)
        old=self.G[i^2];self.G[i^2]=-m
        if c is None:
            while a<b:
                x=(a+b)//2
                if self.charge(j,x,self.G[j],False)>self.safe[j]:b=x
                else:a=x+1
            c=a
        elif c<self.G[j]:
            need(self.charge(j,c,self.G[j],False)>self.safe[j],'projection budget',i,m,c)
        self.G[i^2]=old
        return c
    def sharp(self,i,d,row):
        m=row[0]
        c=self.project(i,m,None)
        r=self.bound(i,d,m,c)
        if r[1]<0 and r[2]!=None:
            h=ceil(r[2]-self.K[i]-ceil(r[1]*d,1000),34500)
            if h>0:
                m=max(m-h,-self.G[i^2])
                c=self.project(i,m,None)
                z=self.bound(i,d,m,c)
                if z[-1]<r[-1]:r=z
        return r
    def choose(self,i,d):
        l,h=self.span(i)
        a,b=l,h
        while a<b:
            m=(a+b+1)//2
            _,r,z,_,n=self.bound(i,d,m)
            if d==None:
                if r<=0:b=m-1
                else:a=m
            elif z<=self.K[i]+min(0,ceil(r*d,1000)):a=m
            else:b=m-1
        if d==None:
            row=self.bound(i,d,a)
            return row if row[1]<=0 else self.bound(i,d,min(h,a+1))
        return min([self.bound(i,d,a),self.bound(i,d,min(h,a+1))],key=lambda row:row[-1])
    def step(self,W,d,stage,ie):
        self.W=W;self.ie=ie
        self.reuse=stage=="forever" and self.kind=="tight"
        A=self.G[:]
        def levels(i,k,h,face):
            a,b=-self.G[i^2],h
            while a<b:
                m=(a+b)//2
                if self.charge(i,m,m if face else h,False)>k:b=m
                else:a=m+1
            return a
        def peak(i):return max(self.K[i],rows[i][-1])+1
        def improve():
            self.safe=[peak(i) for i in range(4)]
            for i in (0,1):
                row=self.sharp(i,d,rows[i])
                if row[-1]<=rows[i][-1]:rows[i]=row
        if self.plan is None:
            self.G=[x+10 for x in A]
            for it in range(16):
                rows=[self.choose(i,d) for i in range(4)]
                if d:improve()
                g=[max(A[i],levels(i,peak(i),self.V[1]+200,True)+1) for i in range(4)]
                if all(a<=b<=a+2 for a,b in zip(g,self.G)):break
                self.G=[max(x,y) for x,y in zip(g,self.G)] if it>=7 else g
            need(it<15,'convergence',stage,self.G)
            end=[levels(i,row[-1],self.G[i],False) for i,row in enumerate(rows)]
        else:
            g,end,cuts,cond=self.plan[len(self.rows)]
            need(all(len(x)==4 and all(type(y)==int for y in x) for x in (g,end,cuts)))
            self.G=g
            need(len(cond)==4 and all(c is None or type(c)==int for c in cond))
            rows=[self.bound(i,d,m,cond[i]) for i,m in enumerate(cuts)]
            self.safe=[peak(i) for i in range(4)]
            for i,c in enumerate(cond):
                if c!=None:self.project(i,cuts[i],c)
        gap=[]
        for i,h in enumerate(self.G):
            e=end[i]
            need(A[i]<=h and -self.G[i^2]<=e<=h and -end[i^2]<=e,'fit',stage,i)
            floor=self.charge(i,h,h,False)
            gap.append(floor-peak(i))
            need(gap[-1]>0,'face',stage,i,A,rows,self.G,gap)
            if d is None:need(rows[i][1]<=0,'hold',stage,i,self.G,rows)
            if e<h:need(self.charge(i,e,h,False)>rows[i][-1],'exit',stage,i)
        self.rows.append([stage,d,list(W),self.G,end,rows,gap])
        if self.debug:print(stage,d,self.G,end,[x[1] for x in rows])
        self.G=end
        self.K=[x[-1] for x in rows]
    def proposed(self):
        return [[g,e,[v[0] for v in z],[v[3] for v in z]] for _,_,_,g,e,z,_ in self.rows]
    def run(self,w,dt=1000,extra=0):
        v,V=self.V
        need(w>=24000 and 24000%dt==0)
        for u in range(0,24000,dt):
            self.step((v*u//24000,ceil(V*(u+dt),24000)),dt,'rise',1800)
        for u in range(24000,w,dt):
            self.step(self.V,min(dt,w-u),'write',1800)
        if self.kind!='loss':self.step(self.V,None,'extend',350)
        for u in range(24000,0,-dt):
            self.step((v*(u-dt)//24000,ceil(V*u,24000)),dt,'fall',1500)
        self.fall=self.G[:]
        if self.kind=='loss' and extra==0:
            return v+self.fall[3],self.fall[2]
        for u in range(0,extra,dt):
            self.step((0,0),min(dt,extra-u),'settle',1300)
        self.step((0,0),None,'forever',350)
        if self.plan!=None:need(len(self.rows)==len(self.plan))
        g=self.rows[-1][3]
        if self.kind=='loss':return -g[2],v+g[3]
        return g[0],v-g[1]
