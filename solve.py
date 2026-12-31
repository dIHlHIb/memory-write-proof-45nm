import os,ctypes as ct
from pathlib import Path
b=Path(os.environ['BUILD'])
D=ct.c_double
f=ct.CDLL(str(b/'sim.so')).simulate
f.argtypes=[ct.c_char_p,ct.c_int,ct.POINTER(D),D,D,D,D,ct.POINTER(D)]
def solve(a,w,r=2,h=1,post=0,m=0):
    out=(D*10)()
    if len(a)!=30 or w<24 or f(bytes(b/'equivalent.pm'),m,(D*30)(*a),r,w,post,h,out):raise ValueError('simulation')
    return list(out)
def hard(v=.97,T=85):
    return [v,T,0,0,25,25]+[-.025]*8+[.025]*8+[-.025]*8
if __name__=='__main__':
    for w in (24,30,35,40,45,50,55,60,65,70,80,90):
        y=solve(hard(),w,post=120,h=.5)
        print(w,*[round(x*1000,2) for x in y])
    for m in (0,1):print(m,solve(hard(),40,h=.25,post=80,m=m))
