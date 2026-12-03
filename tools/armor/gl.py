import json, struct, numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
class G:
    def __init__(s, p):
        b = open(p, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]
        s.j = json.loads(b[20:20 + L]); o = 20 + L; L2 = struct.unpack('<I', b[o:o + 4])[0]; s.bin = b[o + 8:o + 8 + L2]
    def acc(s, i):
        a = s.j['accessors'][i]; bv = s.j['bufferViews'][a['bufferView']]
        dt = CT[a['componentType']]; n = NC[a['type']]; off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        st = bv.get('byteStride'); cnt = a['count']; isz = np.dtype(dt).itemsize * n
        if st and st != isz:
            raw = np.frombuffer(s.bin, np.uint8, count=st * (cnt - 1) + isz, offset=off)
            arr = np.lib.stride_tricks.as_strided(raw, (cnt, isz), (st, 1)).copy().view(dt).reshape(cnt, n)
        else:
            arr = np.frombuffer(s.bin, dt, count=cnt * n, offset=off).reshape(cnt, n)
        if a.get('normalized'): arr = arr.astype(np.float32) / np.iinfo(dt).max
        return arr
def q2m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def trs(n, ov={}):
    M = np.eye(4)
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    t = ov.get('translation', n.get('translation', [0, 0, 0])); r = ov.get('rotation', n.get('rotation', [0, 0, 0, 1])); sc = ov.get('scale', n.get('scale', [1, 1, 1]))
    M[:3, :3] = q2m(r) * np.array(sc)[None]; M[:3, 3] = t; return M
def posed(g, anim_name_prefix='Stand (ID 0', time=0.0):
    j = g.j; ov = {}
    if anim_name_prefix:
        an = [a for a in j['animations'] if a.get('name', '').startswith(anim_name_prefix)][0]
        for ch in an['channels']:
            smp = an['samplers'][ch['sampler']]; tt = g.acc(smp['input'])[:, 0]; vv = g.acc(smp['output'])
            k = int(np.searchsorted(tt, time, side='right') - 1); k = max(0, min(k, len(vv) - 1))
            ov.setdefault(ch['target']['node'], {})[ch['target']['path']] = list(vv[k])
    par = {}
    for i, n in enumerate(j['nodes']):
        for c in n.get('children', []): par[c] = i
    W = {}
    def world(i):
        if i in W: return W[i]
        M = trs(j['nodes'][i], ov.get(i, {}))
        if i in par: M = world(par[i]) @ M
        W[i] = M; return M
    sk = j['skins'][0]; ibm = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    JM = np.stack([world(jt) @ ibm[k] for k, jt in enumerate(sk['joints'])])
    out = []
    for ni, n in enumerate(j['nodes']):
        if 'mesh' not in n: continue
        for pr in j['meshes'][n['mesh']]['primitives']:
            A = pr['attributes']; P = g.acc(A['POSITION']).astype(np.float64)
            if 'JOINTS_0' in A:
                J = g.acc(A['JOINTS_0']).astype(int); Wt = g.acc(A['WEIGHTS_0']).astype(np.float64)
                Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-9)
                Ph = np.c_[P, np.ones(len(P))]
                Q = np.zeros((len(P), 4))
                for c in range(4): Q += Wt[:, c:c + 1] * np.einsum('nij,nj->ni', JM[J[:, c]], Ph)
                P = Q[:, :3]
            else:
                P = (world(ni) @ np.c_[P, np.ones(len(P))].T).T[:, :3]
            I = g.acc(pr['indices'])[:, 0].reshape(-1, 3) if 'indices' in pr else np.arange(len(P)).reshape(-1, 3)
            UV = g.acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None
            out.append(dict(node=n.get('name'), mesh=n['mesh'], mat=pr.get('material'), P=P, I=I, UV=UV))
    return out
