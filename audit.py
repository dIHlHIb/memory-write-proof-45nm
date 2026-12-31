"""Second stamping and comparison calculation. No imports from the prover."""
from fractions import Fraction as F
from math import ceil
import json,gzip
from pathlib import Path
def require(cond,*why):
    if not cond:raise ValueError(why)

class Audit:
    def __init__(self,obj,mode):
        self.mode=mode
        self.table={}
        for row in obj['data']:
            # Even with different proposal tolerances, any certified ceiling
            # for the identical request can be used.
            i=tuple(row[:12])
            self.table[i]=min(row[13],self.table.get(i,10**9))
        self.receipt=obj
        self.t=tuple(obj['data'][0][:2])
        self.loads=[25] if mode=='loss' else [22,25]

    def flow(self,i,band,g,word,sign,q):
        # sign relative to the signed comparison face. Operate on physical
        # nodes independently of DGS iteration in the main implementation.
        v,V=self.rail
        def inv(x):return (v-x[1],V-x[0])
        coords=[(-g[2],g[0]),(-g[3],g[1])]
        coords[i%2]=(band if i<2 else (-band[1],-band[0]))
        X,D=coords
        Y,B=inv(D),inv(X)
        zero=(0,0)
        def get(p,j,d,b,s,direction):
            sense=sign*(1,-1,-1,1)[i]*(1-2*p)
            if self.mode=='loss':
                edges=[direction*(1-2*p)*25]*2
            elif self.mode=='write' and q:
                edges=[-25,-15,-5,5,15,25] if j==1 else [-25,-8,8,25]
            else:edges=[-25,25]
            weight=[-180,550,-200][j] if self.mode=='write' and q else 0
            val=[]
            for a,h in zip(edges,edges[1:]):
                k=(*self.t,p,j,sense,q,*d,b[0]+a,b[1]+h,*s)
                val.append(self.table[k]-min(a*weight*sense,h*weight*sense))
            return max(val)
        if i%2==0:
            internal=(6*get(0,0,X,Y,zero,-1)+2*get(1,0,B,D,zero,-1)
                     +6*get(0,1,Y,X,zero,1)+2*get(1,1,D,B,zero,1))
            access=get(0,2,(0,V) if getattr(self,"released",False) else zero,word,X,-1)
        else:
            internal=(6*get(0,0,Y,X,zero,1)+2*get(1,0,D,B,zero,1)
                     +6*get(0,1,X,Y,zero,-1)+2*get(1,1,B,D,zero,-1))
            access=get(0,2,(0,V) if getattr(self,"released",False) else self.rail,word,Y,-1)
        size=50 if self.mode=='loss' and self.ratio==59 and access<0 else self.ratio
        return internal+F(size*access,50)

    def amount(self,i,band,g,word,s):
        add,shift=(12,3000000) if i%2==0 else ((15,9600000) if self.mode=='write' else (9,5500000))
        y=band[1] if s==1 else band[0]
        d=self.flow(i,band,g,word,s,1)*s+shift*(1 if i<2 else -1)
        return (max if s>0 else min)(34*(d+1000*c*y)/(c+add) for c in self.loads)

    def slabs(self):
        obj=self.receipt
        if self.mode=='loss':
            _,kind,t,v,self.ratio,w,dt,extra=obj['key'];V=v
            seed,rows,vertices,fall,conclusion=obj['results']
            entry=[v,v,-v,-v]
        else:
            _,a,b,v,V,self.ratio,w,dt,extra=obj['key']
            seed,rows=obj['seed'],obj['rows']
            entry=[V,V,5-v,5-v]
            kind=self.mode
        self.rail=(v,V)
        for i in range(4):
            require(self.amount(i,(-entry[i^2],entry[i]),entry,[0,0],1)<=seed[i])
        k=seed
        elapsed=0
        def clock(t):
            if t<=24000:return t
            return min(24000,max(0,24000+w-t))
        for phase,d,word,g,e,checks,_ in rows:
            self.released=(phase=='forever' and kind=='write')
            if phase=='extend':
                require(elapsed==w and d is None and self.mode!='loss')
            if phase=='forever':require(elapsed==w+24000+extra and d is None)
            if phase=='fall' and elapsed==w and kind=='weak':
                entry=[1150,1150,-490,-795]
                point=[1010,1020,-610,-935]
                k=[]
                require(all(m<=n for m,n in zip(prev,point)))
                for i,z,_,_ in vertices:
                    q=point[:2] if i<2 else [-point[2],-point[3]]
                    ref=q+[-q[0],-q[1]]
                    side=entry[:];side[i^1]=point[i^1]
                    require(self.amount(i,[point[i]]*2,ref,self.rail,1)<=z)
                    require(self.flow(i,[point[i],entry[i]],side,self.rail,1,0)<0)
                    require(self.amount(i,[entry[i]]*2,entry,self.rail,-1)>z)
                    k.append(z)
            end=elapsed+(d or 0)
            low,high=sorted([clock(elapsed),clock(end)])
            require(word==[low*v//24000,ceil(F(high*V,24000))],word,elapsed,end)
            peaks=[1+max(a,r[-1]) for a,r in zip(k,checks)]
            for i,(m,r,z,c,n) in enumerate(checks):
                l,h=-g[i^2],g[i]
                require(entry[i]<=h and l<=m<=h and l<=e[i]<=h)
                box=g[:]
                if c!=None:
                    j=i^1
                    require(i<2 and -g[j^2]<=c<=g[j])
                    active=g[:];active[i^2]=-m
                    if c<g[j]:require(self.amount(j,(c,g[j]),active,word,-1)>peaks[j])
                    box[j]=c
                raw=self.flow(i,(m,h),box,word,1,0)
                beta=12 if i%2==0 else 15 if kind=='write' else 9
                require(all(raw*34<=r*(cap+beta) for cap in self.loads))
                if d is None:require(r<=0)
                inc=F(r*(d or 0),1000)
                require(n>=k[i]+inc)
                if z==None:require(m==l)
                else:
                    require(z>=self.amount(i,(l,m),g,word,1))
                    require(n>=z+max(0,inc))
                require(self.amount(i,(h,h),g,word,-1)>peaks[i])
                if e[i]<h:require(self.amount(i,(e[i],h),g,word,-1)>n)
            if elapsed>=w+24000 and kind=='flip':require(g[0]+g[1]<=v)
            elapsed=end;k=[r[-1] for r in checks];entry=prev=e
            if end==w+24000 and self.mode=='loss' and phase=='fall':
                require(v+e[3]<700)
        require(elapsed==w+24000+extra)
        if kind!='late':
            require(phase=='forever')
            if self.mode=='loss':require(-g[2]>=700 and v+g[3]<=300)
            else:require(g[0]<=300 and v-g[1]>=700)

    def vertex(self):
        obj=self.receipt
        _,a,b,v,V,r,s,w=obj['key']
        self.rail=(v,V)
        top=v+250
        broad=[top,top,250,250]
        clock=[0,V]
        require(s<=200 and w==500000)
        moves=obj['results'][2:4]
        seconds=[max(A[-1],B[-1]) for A,B in zip(*moves)]
        require(sum(seconds)<=w-24000)
        for self.ratio in (r,s):
            for i in range(4):
                x=5+(V if i<2 else 0);h=broad[i]
                delta=self.flow(i,(x,x),broad,clock,1,1)+self.flow(i,(h,h),broad,clock,-1,1)
                require(delta<(h-x)*22000)
                left=-250
                for right in (100,310,480,610,790,940,top):
                    guard=broad[:];j=(i+1)%2
                    guard[j]=right;guard[2+j]=-left
                    require(self.flow(i,(x,h),guard,clock,1,0)<=0)
                    left=right
            x=y=top
            for dt,(X,Y) in zip(seconds,obj['plan']):
                require(0<=X<=x and 0<=Y<=y)
                # Physical maxima from the independent gradient receipt.
                diag=25+8*F(9,8)+8+F(self.ratio,50)*F(9,8)
                cross=8*(F(5,8)+F(3,4))
                for i in range(2):
                    u=self.flow(i,([X,Y][i],top),[x,y,250,250],self.rail,1,0)
                    cost=diag*[x-X,y-Y][i]+cross*[y-Y,x-X][i]
                    require(-u*dt>10**6*cost)
                x,y=X,Y
            goal=[200,260,250,250]
            for i,level in enumerate([x,y]):
                h=goal[i]
                require(self.flow(i,(70,h),goal,clock,1,0)<=0)
                end=self.flow(i,(h,h),goal,clock,-1,1)
                for z,g,W in [(level,[x,y,-x,-y],self.rail),(70,goal,clock)]:
                    require(z<h and 22000*(h-z)>self.flow(i,(z,z),g,W,1,1)+end)
