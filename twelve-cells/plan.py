"""Untrusted search wrapper."""
import ctypes as C
import os
from pathlib import Path

class Planner:
    def __init__(self,z):
        self.z = z
        self.start = z["rise"]*1000
        lib = C.CDLL(str(Path(os.environ["BUILD"]).resolve()/"search.so"))
        lib.resetSearch.restype = None
        lib.resetSearch()
        self.f = lib.propose
        self.f.argtypes = [C.POINTER(C.c_int),C.c_int,C.c_int,C.POINTER(C.c_int)]
        self.buffer = (C.c_int*(16*5000))()
        self.calls = 0

    def attempt(self,region,kind,width,config):
        self.calls += 1
        z = self.z
        args = (C.c_int*17)(z["pd"],z["pu"],z["ax"],*z["load"],z["rise"],z["fall"],
                            *region,*z["shift"],*config)
        mode = ("write","miss","blocked","trap").index(kind)
        n = self.f(args,mode,width,self.buffer)
        if n<=0:
            return None,None
        i = 16*(n-1)
        if mode == 0:
            pair = self.buffer[i],region[0]-self.buffer[i+1]
        else:
            pair = -self.buffer[i+6],region[1]+self.buffer[i+7]
        return pair,[*config,[[self.buffer[h:h+4] for h in range(r,r+16,4)] for r in range(0,16*n,16)]]

    def obstruction(self):
        z = self.z
        if z['ax']>z['pu']:
            return
        for v,t in ((z['supply'][1],z['temp'][0]), (z['supply'][0],z['temp'][1])):
            for kind in ['trap','blocked']:
                y,path = self.attempt([v,v,t,t],kind,self.start,[1000,1,1200,800])
                if y and (y[0]>=300 or y[1]<=700):
                    return [z,kind,[v,t,None,path],None]

    def lower(self,v,t):
        point = [v,v,t,t]
        config = [350,1,550,300]
        def test(w):
            y,path = self.attempt(point,"miss",w,config)
            if y and (y[0]>=300 or y[1]<=700):
                return path
        l = self.start
        proof = test(l)
        if proof is None:
            return
        # Trial search can miss a disconnected branch. Only the final
        # point is used, with no inference about neighboring widths.
        h = l+20000
        while h<=800000:
            path = test(h)
            if not path:
                break
            proof,l,h = path,h,self.start+2*(h-self.start)
        while h-l>500:
            m = (l+h)//2
            path = test(m)
            if path:
                proof,l = path,m
            else:
                h = m
        return [v,t,l,proof]

    def cover(self,region,lower,depth=0):
        v,V,t,T = region
        cap = lower*8//5
        configs = [[1100,1,3500,1700],[950,2,3200,1400]]
        if depth>=2:
            configs.append([700,2,2500,1050])
        for config in configs:
            def works(w):
                y,path = self.attempt(region,"write",w,config)
                if y and y[0]<=300 and y[1]>=700:
                    return path
            path = works(cap)
            if path:
                a,b = lower,cap
                while b-a>1500:
                    m = (a+b)//2
                    plan = works(m)
                    if plan:
                        b,path = m,plan
                    else:
                        a = m
                return ["write",b,path]
        if depth>=5 or max(V-v,T-t)<2:
            raise ValueError("no passing plan for "+str(region))
        k = 0 if V-v>=2 and 2*(V-v)>=T-t else 2
        cut = (region[k]+region[k+1])//2
        left,right = region.copy(),region.copy()
        left[k+1],right[k] = cut,cut
        return ["V" if k==0 else "T",cut,[self.cover(child,lower,depth+1) for child in (left,right)]]

    def generate(self):
        block = self.obstruction()
        if block:
            return block
        z = self.z
        v,V = z['supply']
        t,T = z['temp']
        loss = self.lower(v,T)
        if not loss:
            raise ValueError("no failing point found")
        return [z,"pair",loss,self.cover([v,V,t,T],loss[2])]

class Tight(Planner):
    """Optional second experiment. Spend the effort on subboxes at one width."""
    def cover(self,region,lower,depth=0):
        v,V,t,T = region
        w = 27*lower//20
        # Avoid a very broad initial test. Use a finer grid only on
        # the smaller pieces that still miss their voltage goal.
        if V-v<=40 and T-t<=75:
            config = [850,2,2800,1300] if depth<3 else [750,3,2400,1100]
            y,path = self.attempt(region,"write",w,config)
            if y and y[0]<=300 and y[1]>=700:
                return ["write",w,path]
            if depth>=3 and (V-v<=15 or T-t<=15):
                y,path = self.attempt(region,"write",w,[500,4,2100,800])
                if y and y[0]<=300 and y[1]>=700:
                    return ["write",w,path]
        if depth>=6 or max(V-v,T-t)<2:
            raise ValueError("unresolved refinement "+str(region))
        k = 0 if V-v>=2 and 2*(V-v)>=T-t else 2
        cut = (region[k]+region[k+1])//2
        left,right = region.copy(),region.copy()
        left[k+1],right[k] = cut,cut
        body = [self.cover(r,lower,depth+1) for r in (left,right)]
        return ["V" if k==0 else "T",cut,body]
