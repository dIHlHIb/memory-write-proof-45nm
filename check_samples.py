"""Stress every terminal box against the upstream scalar AD equations."""
from replay import *
def check(group):
    b=Path(os.environ['BUILD'])
    D=ct.c_double
    f=ct.CDLL(str(b/'sample.so')).stress
    f.argtypes=[ct.c_char_p,I,ct.POINTER(I),ct.POINTER(D)]
    n=0;least_i=least_q=float("inf")
    for key,obj in files('evidence',group):
        rows=obj['data'];out=(D*3)()
        arr=(I*(len(rows)*17))(*(e for row in rows for e in row))
        need(f(bytes(b/'equivalent.pm'),len(rows),arr,out)==0)
        n+=int(out[0]);least_i=min(least_i,out[1]);least_q=min(least_q,out[2])
        need(least_i>=0 and least_q>=0,group,key,list(out))
    print(group,n,'minimum slack micro-mA, micro-fC',least_i,least_q,flush=True)
if __name__=='__main__':
    for group in sys.argv[1:] or groups:check(group)
