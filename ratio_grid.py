"""Diagnose the first lost sizing step on the fixed partition."""
from ratio import *
case=(0,6,1024,1030)
for r in range(64,59,-1):
    p=pair(case,r,hints())
    try:
        rows=p.path()
        direct=sum(row[-1] for row in rows)
        if direct>476000:rows=refine(p,rows)
        refined=sum(row[-1] for row in rows)
        print(case,r,'proposed high time fs',direct,refined,'candidate' if refined<=476000 else 'unknown')
    except ValueError as e:print(case,r,'unknown',e)
