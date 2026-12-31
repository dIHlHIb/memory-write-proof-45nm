from pathlib import Path
import os,hashlib
p=Path(os.environ['BUILD']).resolve()
def file(name,h):
    s=(p/name).read_bytes()
    if hashlib.sha256(s).hexdigest()!=h:raise ValueError(name)
    return s.decode()
for name,h in [("interval.h","2ff94c59bbbdf01f72472bc8c46610a5f7d016ad3ed450af7f3eca11291e1237"),("clip.h","d24f2ab1381526712cd3639cfae859d9c7dfbce044307c6f8e867e5ae3e30c5b"),("params.inc","e528b36c5b07022a7caf1695d6fa4052304ca01ea214c8aac0c4c1d77fcdde29")]:file(name,h)
s=file("device.h","a45bbb369f486d8dd8a02e232b765768a037a14a031e536e513e9e06f2159e8a")
s=s[:s.index('inline int input')]+'static B Tcell(0,85),Tk,thermal;\n'+s[s.index('const B thermal0'):]
(p/'dev.h').write_text(s)
s=file("jet.hpp","e32656fc043060e6c308eddaaac26ca565fd646d1478a3ba632718971b719abc").replace('"device.h"','"dev.h"')
s=s[:s.index('static const Device card')]+s[s.index('using Gradient'):]
(p/'grad.hpp').write_text(s)
s=file("law.hpp","a2443bece8a152419c0c8a34415a4e0a90ce6afb2d05587d8148630e4b43a742").replace('"jet.hpp"','"grad.hpp"')
s=s.replace('inline Four eval(int pol,','inline Four eval(const Device &c,const Device& mid,').replace('    const auto &c=card[pol];','').replace('    const Device& mid=middle[pol];','')
s=s[:s.index('    T qb=')]+'''    return {{1e15*q,1e15*qg,1e15*qs,0},0,{}};
}
'''
(p/'charge.hpp').write_text(s)
