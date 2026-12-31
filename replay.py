"""Offline arithmetic check. Saved device enclosures are trusted inputs."""
from generate import *
from loss import validate_loss
from audit import Audit
from fractions import Fraction as F

def read(path):
    def unique(kv):
        obj=dict(kv)
        need(len(obj)==len(kv),'duplicate field')
        return obj
    def invalid_number(s):
        raise ValueError(('noninteger',s))
    return json.loads(gzip.decompress(path.read_bytes()),object_pairs_hook=unique,
                      parse_float=invalid_number,parse_constant=invalid_number)

def manifest():
    seen=set()
    for line in Path('SHA256SUMS').read_text().splitlines():
        expected,name=line.split('  ',1)
        p=Path(name)
        need(name not in seen and Path.cwd() in p.resolve().parents
             and hashlib.sha256(p.read_bytes()).hexdigest()==expected,name)
        seen.add(name)
    expected={f'evidence/{g}/{f}' for g in groups for f in inventory(g)}
    expected.update(('cell.json','jac.log','adversary.json','refined.json','refined.log',
                     'proof.py','audit.py','verify.py','ratio.py','loss.py','generate.py','replay.py'))
    need(expected<=seen,'incomplete manifest')
    print('Distribution hashes match')

def coverage(cases):
    # Every closed unit square must be contained in one of the integer boxes.
    for a,b,c,d in cases:
        need(all(type(x)==int for x in (a,b,c,d)) and 0<=a<b<=85 and 970<=c<d<=1030)
    for t in range(85):
        for v in range(970,1030):
            need(sum(a<=t<b and c<=v<d for a,b,c,d in cases)==1,'partition',t,v)

def derivatives(path):
    rows=path.read_text().splitlines()
    need(len(rows)==36)
    calls=leaves=0
    prior=None
    for n,line in enumerate(rows):
        t=10*(n//4)
        a,b,k,total,leaf,*bounds=line.split()
        need([int(a),int(b),int(k)]==[t,min(85,t+10),n%4])
        need(calls<int(total) and leaves<int(leaf)<=int(total))
        calls,leaves=int(total),int(leaf)
        need(len(bounds)==8 and calls==2*(leaves-n-1),'gradient tree')
        now=list(map(F,bounds))
        for j,limit in enumerate([F(9,8),1,F(5,8),F(3,4)]):
            l,h=now[2*j:2*j+2]
            need(0<=l<=h<=limit)
            if prior:
                need(l<=prior[2*j] and prior[2*j+1]<=h,'cumulative gradient')
                if n%4>=2 and j in (1,3):
                    need(now[2*j:2*j+2]==prior[2*j:2*j+2],'access gradient')
        prior=now
    print('Gradient receipt',leaves,'leaves')

def inventory(group):
    need(group in groups,'group')
    if group=='loss':return {k+'.json.gz':(k,) for k in failures}
    if group in ('write','flip'):
        data={filename(c):(c,dt) for c,dt in (strict if group=='write' else fast)}
    else:data={filename(c):(c,) for c in (rcases() if group=='ratio' else uppercases())}
    coverage([v[0] for v in data.values()])
    return data
def validate_one(group,key,obj):
    # Check the stronger published margins as well as the deck thresholds.
    fields={'key','plan','data'}
    fields.update(('seed','rows','result') if group in ('write','flip') else ('results',))
    need(set(obj)==fields,'unexpected or missing fields')
    if group in ('write','flip'):
        strict=group=='write'
        p=validate(obj,key[0],200,59000 if strict else 44000,key[1],
                   0 if strict else 45000,'tight' if strict else 'all')
        x,y,gap=obj['result']
        need(x<=60 and y>=700 if strict else x<=63 and y>=761 and gap>=165,'levels')
    elif group=='loss':
        p=validate_loss(key[0],obj)
        x,y=obj['results'][-1]
        if key[0]=='late':need(x<=698)
        elif key[0]=='back':need(970+p.fall[3]<=320 and x>=775 and y<=32)
        else:need(-p.fall[2]>=857 and 1030+p.fall[3]<=26 and x>=1022 and y<=6)
    else:
        need(group in ('ratio','upper'),'group')
        p=validate_pair(key[0],64 if group=='ratio' else 80,obj)
        need(obj['results'][-1]<=465366,'published high time')
    return p

def check_replacement(rows,original):
    """Only the local manifest-bound receipts can be used on trust.
    Recompute any difference, even when a bogus bound is inactive."""
    if rows==original:return
    terminals(rows)
    trusted={tuple(r) for r in original}
    engine=None
    changed=0
    for row in rows:
        if tuple(row) in trusted:continue
        need(os.environ.get('BUILD') and (Path(os.environ['BUILD'])/'cover.so').is_file(),
             'new device evidence needs a private build')
        if engine is None:engine=Cover()
        need(engine.test(row[:13],row[13],30000)==row[14:],'device recheck',row)
        changed+=1
    if changed:print('Recomputed',changed,'replacement bounds')

def files(src,group):
    folder=Path(src)/group
    items=inventory(group)
    need({p.name for p in folder.glob('*.json.gz')}==set(items),group,'coverage')
    for f,key in items.items():
        candidate=folder/f
        local=Path('evidence')/group/f
        obj=read(candidate)
        if candidate.resolve()!=local.resolve():
            check_replacement(obj['data'],read(local)['data'])
        yield key,obj
def replay(src):
    derivatives(Path('jac.log'))
    for group in groups:
        n=0;boxes=0;summary=[]
        for key,obj in files(src,group):
            p=validate_one(group,key,obj)
            n+=len(p.cache);boxes+=sum(x[14] for x in obj['data'])
            a=Audit(obj,group)
            if group in ('ratio','upper'):
                a.vertex();summary.append(obj['results'][-1])
            else:
                a.slabs()
                if group=='loss':
                    print('  failure',key[0],'faces at shutoff',p.fall,'test',obj['results'][-1])
                else:summary.append(obj['result'])
        print(group,len(inventory(group)),'cases',n,'bounds',boxes,'subdivision visits',flush=True)
        if group in ('write','flip'):
            print('  X below',max(x[0] for x in summary),'Y above',min(x[1] for x in summary),
                  'mV, minimum gap',min(x[2] for x in summary),'mV')
        if group in ('ratio','upper'):print('  high time needed <=',max(summary),'fs')
    print('Passed both arithmetic checks')

def numerical():
    a=json.loads(Path('adversary.json').read_text())
    records=json.loads(Path('refined.json').read_text())
    check_runs(a,records)

def check_runs(a,records):
    post_time={'levels':0,'return':320,'ratio':150}
    need(set(a)==set(post_time),'adversaries')
    for name,p in a.items():
        need(p==([1.03,0] if name=='ratio' else [.97,85])+[0,0,25,25]+[-.025]*8+[.025]*8+[-.025]*8)
    log=Path('refined.log').read_text().splitlines()
    need(len(log)==len(records)+1)
    labels=set()
    for i,(mode,x,m,h,post,y) in enumerate(records):
        need(post==post_time[mode],'post time')
        need(log[i].split()==list(map(str,[mode,x,m,h]+[round(v*1000,6) for v in y[4:8]])),
             'refinement log')
        need(len(y)==10 and all(abs(v)<1.5 for v in y))
        if mode=='return':fail=y[7]<y[6]
        else:fail=y[4]>=.3 or y[5]<=.7
        need(fail==(x in (48.318,30.191,.60027,.60,.5)),mode,x)
        labels.add((mode,x,m,h))
    expected={(mode,x,m,h) for mode,pair in [('return',[30.191,30.192]),('levels',[48.318,48.319]),
            ('ratio',[.50,.60,.60027,.60028])] for x in pair for m in range(2)
            for h in ([.25,.125] if mode=='ratio' else [.125,.0625,.03125])}
    need(labels==expected and len(labels)==len(records))
    print(len(records),'saved numerical runs consistent, no integration guarantee')
if __name__=='__main__':
    need(len(sys.argv)<=2,'usage: replay.py [evidence folder]')
    manifest()
    replay(sys.argv[1] if len(sys.argv)>1 else 'evidence')
    numerical()
