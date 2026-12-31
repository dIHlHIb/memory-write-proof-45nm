"""Check refusal if the deck binding, coverage, budget or conclusion is damaged."""
from replay import *
from copy import deepcopy
def reject(title,f):
    try:f()
    except (KeyError,ValueError,IndexError):
        print('rejected',title)
        return
    raise AssertionError(title)
def trial(group,key,obj,name,modify):
    z=deepcopy(obj)
    modify(z)
    reject(name,lambda:validate_one(group,key,z))
if __name__=='__main__':
    reject('gap',lambda:coverage([c for c,d in strict[1:]]))
    reject('overlap',lambda:coverage([c for c,d in strict]+[strict[-1][0]]))
    key,o=next(files('evidence','write'))
    for name,f in [
        ('changed deck',lambda x:x['key'].__setitem__(0,'0'*64)),
        ('shorter pulse',lambda x:x['key'].__setitem__(6,58000)),
        ('clock',lambda x:x['rows'][1][2].reverse()),
        ('missing bound',lambda x:x['data'].pop()),
        ('bad ceiling',lambda x:x['data'][0].__setitem__(16,999999999)),
        ('wrong terminal',lambda x:x['data'][0].__setitem__(3,9)),
        ('repeated receipt',lambda x:x['data'].append(x['data'][1])),
        ('shunt',lambda x:x['seed'].__setitem__(0,100)),
        ('smaller guard',lambda x:x['plan'][0][0].__setitem__(0,850)),
        ('missing infinite hold',lambda x:x['plan'].pop()),
        ('projection',lambda x:x['plan'][0][3].__setitem__(0,0)),
        ('inward rate',lambda x:x['rows'][-1][5][0].__setitem__(1,1))]:
        trial('write',key,o,name,f)
    key,o=next(files('evidence','ratio'))
    trial('ratio',key,o,'empty descent',lambda x:x['plan'].clear())
    trial('ratio',key,o,'jump',lambda x:x['plan'][0].__setitem__(0,5))
    trial('ratio',key,o,'moved ratio',lambda x:x['key'].__setitem__(5,60))
    key,o=next((k,j) for k,j in files('evidence','loss') if k[0]=='weak')
    trial('loss',key,o,'changed vertex',lambda x:x['results'][2][0].__setitem__(2,42))
    reject('fractional gap',lambda:coverage([(0,84.5,970,1030)]))
    key,o=next(files('evidence','write'))
    trial('write',key,o,'unsupported premise',lambda z:z.update(reuse=False))
    trial('write',key,o,'missing high dwell',lambda z:z['plan'].pop(
        next(i for i,row in enumerate(z['rows']) if row[0]=='extend')))
    trial('write',key,o,'free data replaced by fixed',lambda z:next(
        r for r in z['data'] if r[3]==2 and r[6]==0 and r[7]==980).__setitem__(7,0))
    trial('write',key,o,'impossible tree',lambda z:z['data'][0].__setitem__(14,1))
    trial('write',key,o,'false high result',lambda z:z['result'].__setitem__(1,701))
    # This specific inactive centered-charge term formerly passed both
    # arithmetic tests with an absurd trusted ceiling in a replacement file.
    wrong=deepcopy(o['data'])
    wrong[0][13]=wrong[0][16]=-999999999
    reject('forged replacement ceiling',lambda:check_replacement(wrong,o['data']))
    for k,z in files('evidence','loss'):
        trial('loss',k,z,'wrong input '+k[0],lambda x:x['key'].__setitem__(3,1000))
    key,o=next(files('evidence','upper'))
    trial('upper',key,o,'truncated ratio band',lambda z:z['key'].__setitem__(6,199))
    trial('upper',key,o,'false duration',lambda z:z['results'].__setitem__(-1,0))
    samples=json.loads(Path('adversary.json').read_text())
    runs=json.loads(Path('refined.json').read_text())
    reject('missing inputs',lambda:check_runs({},runs))
    runs[0][4]=17
    reject('wrong simulation horizon',lambda:check_runs(samples,runs))
    class BadGradient:
        def read_text(self):
            text=Path('jac.log').read_text()
            return text.replace('14056 7029','14056 7028',1)
    reject('impossible gradient tree',lambda:derivatives(BadGradient()))
    print('refusal tests passed')
