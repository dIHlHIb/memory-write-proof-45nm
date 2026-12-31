"""Recompute the saved terminal bounds with strict C++ intervals, serially."""
from replay import *

def recheck(group):
    t=time.monotonic()
    for key,obj in files('evidence',group):
        if group=='write':
            build(None,key[0],200,59000,key[1],0,kind='tight',record=obj)
            continue
        p=validate_one(group,key,obj)
        cover=Cover()
        for k,bound in p.cache.items():
            need(cover.test(k,bound,30000),'unresolved',group,key,k)
        print('accepted',group,key,len(p.cache),cover.total,'boxes',flush=True)
    print(group,'fresh terminal bounds and comparison',time.monotonic()-t,flush=True)

if __name__=='__main__':
    for group in sys.argv[1:] or groups:
        need(group in groups)
        recheck(group)
