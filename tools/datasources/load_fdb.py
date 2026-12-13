import sys, json, glob, os
from lupa import LuaRuntime
d = sys.argv[1]; out = sys.argv[2]
L = LuaRuntime(unpack_returned_tuples=True)
toc = open(os.path.join(d, os.path.basename(d)+'.toc')).read().split()
files = [f for f in toc if f.endswith('.lua')]
for f in files:
    L.execute(open(os.path.join(d,f), encoding='utf-8').read())
G = L.globals()
name = 'ForeverDBFull' if 'Full' in d else 'ForeverDB'
D = G[name]
def py(v, depth=0):
    if L.eval('type')(v) == 'table':
        keys = list(v.keys())
        if keys and all(isinstance(k,int) for k in keys) and sorted(keys)==list(range(1,len(keys)+1)):
            return [py(v[k]) for k in sorted(keys)]
        return {str(k): py(v[k]) for k in keys}
    return v
want = sys.argv[3].split(',')
print({k: (len(list(D[k].keys())) if D[k] is not None and L.eval('type')(D[k])=='table' else None) for k in D.keys()} if want==['?'] else '')
if want != ['?']:
    res = {}
    for k in want:
        if D[k] is not None: res[k] = py(D[k])
    json.dump(res, open(out,'w'))
    print({k: len(v) for k,v in res.items()})
