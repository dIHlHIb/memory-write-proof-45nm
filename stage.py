"""Copy pinned read-cycle files into a separate private build. No fetching."""
from pathlib import Path
import os,hashlib,shutil,sys
if not __debug__: raise ValueError("no -O")
root=Path(os.environ['SRAM']).resolve()
b=Path(os.environ['BUILD']).resolve()
if root==b or Path.cwd() in (b,*b.parents):raise ValueError("separate private BUILD required")
b.mkdir(parents=True,exist_ok=True)
for line in Path("UPSTREAM.sha256").read_text().splitlines():
    h,name=line.split()
    f=root/name
    if hashlib.sha256(f.read_bytes()).hexdigest()!=h:raise ValueError(name)
    if name.endswith(('.h','.hpp')):shutil.copyfile(f,b/f.name)
# Same geometry changes as SENSE, including the doubled series term.
def patch(name,changes):
    path=b/name
    txt=path.read_text()
    for x,y in changes:
        if x not in txt:raise ValueError(x)
        txt=txt.replace(x,y)
    path.write_text(txt)
patch('device.h',[('dec(1e-6)','dec(.5e-6)'),('dec(1e-13)','dec(.5e-13)'),
                  ('dec(1.3e-6)','dec(.8e-6)'),('rs=.5*','rs=1.*')])
patch('law.hpp',[('dec(1.1e-13)','dec(.55e-13)'),('dec(.5)*c.prt','dec(1.)*c.prt'),
 ('T area=c.W*c.L*centroid(c,v);','''unit.v=meet(unit.v,B((B(2)/3).lo,1));
    source.v=meet(source.v,B(dec(.4).lo,.5));
    drain.v=meet(drain.v,B((B(4)/15).lo,.5));
    drive.v=meet(drive.v,B(0,v.v.hi));
    T area=c.W*c.L*centroid(c,v);'''),
 ('T area0=c.W*c.L*c.cp','thick.v=meet(thick.v,B(0,c.debye.hi)); T area0=c.W*c.L*c.cp')])
sys.path.insert(0,str(root/'law'))
import card
(b/'params.inc').write_text(card.parameters(Path(os.environ['CARD'])))
exec(compile((root/'law/series.py').read_text(),'series.py','exec'),{})
