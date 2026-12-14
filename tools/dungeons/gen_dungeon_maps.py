# Dungeon maps for AetherLedger (Ledger 1.27.0, user Dec 14 07:19 "Go").
# From ForeverDB_Nav_Instances (the walkable floor of each instance, built from
# the WoW Forever client's own files; GPL-3.0) and ForeverDB's spawn heights
# (spwz): the map art (flat, by floor height), where each boss stands, and a
# path network built from real walking paths between those spots.
# Usage (sources as in tools/datasources/README.md and tools/dungeons/README.md):
#   python3 -I gen_dungeon_maps.py /tmp/src/fdb <repo root> /tmp/bosses.json
import sys, os, math, heapq, json, re
from collections import defaultdict, deque
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from navdec import polys
FDB, REPO, BOSSES = sys.argv[1:4]
NAV = os.path.join(FDB, 'ForeverDB_Nav_Instances', 'ForeverDB_Nav_Instances.lua')

# ---------------------------------------------------------------- the dungeons drawn so far
# spots: world x, y, z (ForeverDB spwz); start = where you enter; skip = floor the game never lets you walk on
# (behind the entrance portal); links = ramps the mesh lost (found by the gap check: closest floors
# of two parts, here 5.6 yd apart and 6 yd up, at the foot of the crag's ramp).
MAPS = {
    43: dict(name="Wailing Caverns", start=(-163, 133, -74),
             skip=lambda x, y, z: x < -170 and 50 < y < 350,
             links=[((-286, 1, -64), (-289, -3, -58))],
             water=-100,                               # floor below this height is the river and its pools
             order=["Lady Anacondra", "Kresh", "Lord Cobrahn", "Lord Pythas", "Skum", "Lord Serpentis",
                    "Verdan the Everliving", "Mutanus the Devourer"],   # the guides' route (Icy Veins, Warcraft Wiki)
             spots={"Lady Anacondra": [(43, 183, -89), (-55, 275, -93), (-71, 120, -90), (15, 297, -88)],
                    "Kresh": [(-64, 319, -107)], "Lord Cobrahn": [(-151, 414, -73)], "Lord Pythas": [(37, -241, -79)],
                    "Skum": [(-286, -314, -69)], "Lord Serpentis": [(-120, -25, -29)],
                    "Verdan the Everliving": [(-82, 32, -31)],
                    "Mutanus the Devourer": [(115, 240, -94)]},     # appears at Naralex
             extra={"Disciple of Naralex": (-135, 125, -78)}),
}

def K(v): return (round(v[0] * 2), round(v[1] * 2), round(v[2] * 2))
def inside(p, x, y):
    pos = neg = False; n = len(p)
    for j in range(n):
        ax, ay = p[j][0], p[j][1]; bx, by = p[(j + 1) % n][0], p[(j + 1) % n][1]
        c = (bx - ax) * (y - ay) - (by - ay) * (x - ax)
        if c > 0.01: pos = True
        elif c < -0.01: neg = True
        if pos and neg: return False
    return True

class Mesh:
    def __init__(self, inst):
        self.P = polys(NAV, inst); P = self.P
        edges = defaultdict(list)
        for i, (a, p, tl) in enumerate(P):
            for j in range(len(p)):
                edges[tuple(sorted((K(p[j]), K(p[(j + 1) % len(p)]))))].append(i)
        self.adj = adj = defaultdict(set)
        self.bound = []                                  # (a, b) edges with nothing across: walls
        for e, l in edges.items():
            for a in l:
                for b in l:
                    if a != b: adj[a].add(b)
        lines = defaultdict(list)                        # across tiles (reference reader's borderLinks)
        for i, (a, p, (X1, Y1, T)) in enumerate(P):
            for j in range(len(p)):
                A, B = p[j], p[(j + 1) % len(p)]
                for c, val in ((0, X1), (0, X1 - T), (1, Y1), (1, Y1 - T)):
                    if abs(A[c] - val) < 0.6 and abs(B[c] - val) < 0.6:
                        lo, hi = sorted((A[1 - c], B[1 - c])); lines[(c, round(val))].append((i, lo, hi, (A[2] + B[2]) / 2))
        for l in lines.values():
            for x in range(len(l)):
                for y in range(x + 1, len(l)):
                    i, lo, hi, z = l[x]; i2, lo2, hi2, z2 = l[y]
                    if i != i2 and P[i][2] != P[i2][2] and min(hi, hi2) - max(lo, lo2) > 0.5 and abs(z - z2) < 3:
                        adj[i].add(i2); adj[i2].add(i)
        self.link = set()
    def cen(self, i):
        p = self.P[i][1]; n = len(p)
        return (sum(v[0] for v in p) / n, sum(v[1] for v in p) / n, sum(v[2] for v in p) / n)
    def pz(self, i, x, y):
        p = self.P[i][1]; (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p[0], p[1], p[2]
        ux, uy, uz = bx - ax, by - ay, bz - az; vx, vy, vz = cx - ax, cy - ay, cz - az
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        return self.cen(i)[2] if abs(nz) < 1e-6 else az - (nx * (x - ax) + ny * (y - ay)) / nz
    def locate(self, x, y, z):
        best = None
        for i, (a, p, t) in enumerate(self.P):
            if inside(p, x, y):
                dz = abs(self.pz(i, x, y) - z)
                if best is None or dz < best[0]: best = (dz, i)
        if best and best[0] < 8: return best[1]
        return min(range(len(self.P)), key=lambda i: math.dist(self.cen(i), (x, y, z)))
    def comp(self, s):
        seen = {s}; q = deque([s])
        while q:
            k = q.popleft()
            for m in self.adj[k]:
                if m not in seen: seen.add(m); q.append(m)
        return seen
    def add_link(self, A, B):
        a = self.locate(*A); b = self.locate(*B)
        self.adj[a].add(b); self.adj[b].add(a); self.link |= {(a, b), (b, a)}
    def portal(self, i, j):
        if (i, j) in self.link:
            c1, c2 = self.cen(i), self.cen(j); m = ((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2); return m, m
        pi, pj = self.P[i][1], self.P[j][1]
        S = set(K(v) for v in pj); sh = [v for v in pi if K(v) in S]
        if len(sh) >= 2: return sh[0][:2], sh[1][:2]
        for x in range(len(pi)):
            A, B = pi[x], pi[(x + 1) % len(pi)]
            for y in range(len(pj)):
                C, D = pj[y], pj[(y + 1) % len(pj)]
                for c in (0, 1):
                    if abs(A[c] - B[c]) < 0.6 and abs(C[c] - D[c]) < 0.6 and abs(A[c] - C[c]) < 0.8:
                        o = 1 - c; lo = max(min(A[o], B[o]), min(C[o], D[o])); hi = min(max(A[o], B[o]), max(C[o], D[o]))
                        if hi - lo > 0.5:
                            p1 = [0, 0]; p2 = [0, 0]; p1[c] = p2[c] = A[c]; p1[o] = lo; p2[o] = hi
                            return tuple(p1), tuple(p2)
        c1, c2 = self.cen(i), self.cen(j); m = ((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2); return m, m
    def astar(self, s, t):
        T = self.cen(t); g = {s: 0}; prev = {s: None}; h = [(0, s)]
        while h:
            f, k = heapq.heappop(h)
            if k == t: break
            ck = self.cen(k)
            for m in self.adj[k]:
                cm = self.cen(m); d = math.dist(ck, cm) * (3 if self.P[m][0] == 2 else 1)
                if g[k] + d < g.get(m, 1e18):
                    g[m] = g[k] + d; prev[m] = k; heapq.heappush(h, (g[m] + math.dist(cm, T), m))
        if t not in prev: return None
        seq = [t]
        while prev[seq[-1]] is not None: seq.append(prev[seq[-1]])
        return seq[::-1]
    def path(self, A, B):
        seq = self.astar(self.locate(*A), self.locate(*B))
        if not seq: return None
        mids = [(A[0], A[1], 0, A[2])]
        for k in range(len(seq) - 1):
            l, r = self.portal(seq[k], seq[k + 1]); mx, my = (l[0] + r[0]) / 2, (l[1] + r[1]) / 2
            mids.append((mx, my, k + 1, (self.pz(seq[k], mx, my) + self.pz(seq[k + 1], mx, my)) / 2))
        mids.append((B[0], B[1], len(seq) - 1, B[2]))
        def ok(a, b):   # a straight line that stays on the floor, at the floor's height (no cutting between levels)
            cand = seq[max(0, a[2] - 1):min(len(seq) - 1, b[2] + 1) + 1]
            n = max(2, int(math.dist(a[:2], b[:2])))
            z = a[3]
            for q in range(n + 1):
                x = a[0] + (b[0] - a[0]) * q / n; y = a[1] + (b[1] - a[1]) * q / n
                hit = [self.pz(k, x, y) for k in cand if inside(self.P[k][1], x, y)]
                hit = [h for h in hit if abs(h - z) < 2.5]
                if not hit: return False
                z = min(hit, key=lambda h: abs(h - z))
            return abs(z - b[3]) < 3
        out = [mids[0]]; i = 0
        while i < len(mids) - 1:
            j = len(mids) - 1
            while j > i + 1 and not ok(mids[i], mids[j]): j -= 1
            out.append(mids[j]); i = j
        return [(x, y, z) for x, y, _, z in out]

def build(inst, spec, bosses):
    M = Mesh(inst)
    for A, B in spec['links']: M.add_link(A, B)
    R = [i for i in M.comp(M.locate(*spec['start'])) if not spec['skip'](*M.cen(i))]
    Rs = set(R)
    spots = spec['spots']
    for n, l in spots.items():
        for s in l: assert M.locate(*s) in Rs, (n, s)
    # ---- art: flat floors by height, river water, wall lips
    xs = [v[0] for i in R for v in M.P[i][1]]; ys = [v[1] for i in R for v in M.P[i][1]]; zs = [M.cen(i)[2] for i in R]
    X0, X1, Y0, Y1 = min(xs) - 6, max(xs) + 6, min(ys) - 6, max(ys) + 6
    Z0, Z1 = min(zs), max(zs)
    TW = 2048; ppy = (TW - 8) / (Y1 - Y0)
    w, h = int((Y1 - Y0) * ppy) + 1, int((X1 - X0) * ppy) + 1
    TH = 1 << (h - 1).bit_length()
    SS = 2
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def tp(x, y): return ((Y1 - y) * ppy * SS, (X1 - x) * ppy * SS)
    BANDS = [(52, 60, 74), (66, 75, 90), (82, 92, 108), (98, 109, 126), (116, 128, 146)]
    WATER = (34, 74, 112)
    LIP = (138, 150, 168)
    def band(z):
        if spec.get('water') is not None and z < spec['water']: return WATER
        b = min(len(BANDS) - 1, int((z - Z0) / (Z1 - Z0 + 1e-6) * len(BANDS)))
        return BANDS[b]
    for i in sorted(R, key=lambda i: M.cen(i)[2]):
        d.polygon([tp(v[0], v[1]) for v in M.P[i][1]], fill=band(M.cen(i)[2]) + (255,))
    # wall lips: an edge with no floor across it, drawn on the higher floors so ledges read
    cnt = defaultdict(int)
    for i in R:
        p = M.P[i][1]
        for j in range(len(p)): cnt[tuple(sorted((K(p[j]), K(p[(j + 1) % len(p)]))))] += 1
    for i in sorted(R, key=lambda i: M.cen(i)[2]):
        p = M.P[i][1]
        if band(M.cen(i)[2]) == WATER: continue
        for j in range(len(p)):
            A, B = p[j], p[(j + 1) % len(p)]
            X1t, Y1t, Tt = M.P[i][2]
            seam = any(abs(A[c] - v) < 0.6 and abs(B[c] - v) < 0.6
                       for c, v in ((0, X1t), (0, X1t - Tt), (1, Y1t), (1, Y1t - Tt)))   # a tile's edge, not a wall
            if cnt[tuple(sorted((K(A), K(B))))] == 1 and not seam:
                (ax, ay), (bx, by) = tp(A[0], A[1]), tp(B[0], B[1])
                d.line([(ax, ay), (bx, by)], fill=LIP + (255,), width=SS * 2)
    im = im.resize((w, h), Image.LANCZOS)
    tex = Image.new('RGBA', (TW, TH), (0, 0, 0, 0)); tex.paste(im, (0, 0))
    media = os.path.join(REPO, 'AetherLedger', 'Media'); os.makedirs(media, exist_ok=True)
    tex.save(os.path.join(media, 'dungeon_%d.tga' % inst), format='TGA', compression='tga_rle')
    # ---- the path network: real walking paths between every pair of spots, joined where they meet
    pts = [('start', spec['start'])] + [(n, s) for n, l in spots.items() for s in l] + [(n, s) for n, s in spec['extra'].items()]
    nodes, edges = [], set()
    def node(x, y, z):
        for k, (nx_, ny_, nz_) in enumerate(nodes):
            if math.hypot(nx_ - x, ny_ - y) < 5 and abs(nz_ - z) < 4: return k
        nodes.append((x, y, z)); return len(nodes) - 1
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            pth = M.path(pts[a][1], pts[b][1])
            assert pth, (pts[a][0], pts[b][0])
            ids = [node(*q) for q in pth]
            for u, v in zip(ids, ids[1:]):
                if u != v: edges.add((min(u, v), max(u, v)))
    order = spec['order']
    blist = sorted(bosses, key=lambda b: order.index(b['name']) if b['name'] in order else 99)
    return dict(inst=inst, name=spec['name'], X1=X1, Y1=Y1, ppy=ppy, w=w, h=h, TW=TW, TH=TH,
                start=spec['start'], spots=spots, extra=spec['extra'], nodes=nodes, edges=sorted(edges), bosses=blist)

def lua_str(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
def main():
    att = json.load(open(BOSSES))
    ids = {}
    for l in open(os.path.join(FDB, 'tools', 'navmesh', 'dungeons.txt')):
        m = re.match(r'(\d+) \d+ (.+)', l.strip())
        if m: ids[m.group(2)] = int(m.group(1))
    # ATT's names for the instances -> the game's map ids (dungeons.txt, from Map.db2; two raids from ForeverDB dstat)
    ALIAS = {"The Stockade": "Stormwind Stockade", "Hall of Thanes": "The Hall of Thanes", "The Temple of Atal'hakkar": "Sunken Temple"}
    EXTRA_IDS = {"Hyjal Summit": 2981, "Barrow Deeps": 3052}
    out = ['-- Dungeon bosses and maps (generated by tools/dungeons/gen_dungeon_maps.py; don\'t edit by hand).',
           '-- Bosses: AllTheThings\' WoW Forever database (MIT) with ForeverDB\'s levels and spellings (GPL-3.0).',
           '-- Maps: ForeverDB_Nav_Instances (the walkable floor from the WoW Forever client\'s files, GPL-3.0)',
           '-- and ForeverDB\'s spawn spots. See DATA_NOTICE.txt.',
           '-- AetherLedger_DungeonBosses[instance map id] = { name = "...", { "boss", level [, wing] }, ... }',
           'AetherLedger_DungeonBosses = {']
    missing = []
    for name, bl in sorted(att.items()):
        mid = ids.get(ALIAS.get(name, name)) or EXTRA_IDS.get(name)
        if not mid: missing.append(name); continue
        spec = MAPS.get(mid)
        if spec: bl = sorted(bl, key=lambda b: spec['order'].index(b['name']) if b['name'] in spec['order'] else 99)
        rows = []
        for b in bl:
            wing = b['wing'] and b['wing'].replace('SCARLET_MONASTERY_', '').title()
            rows.append('{ %s, %s%s }' % (lua_str(b['name']), b['level'] or 'nil', (', ' + lua_str(wing)) if wing else ''))
        out.append('    [%d] = { name = %s, %s },' % (mid, lua_str(name), ', '.join(rows)))
    out.append('}')
    out.append('-- AetherLedger_DungeonMaps[instance map id]: the art (texture, size), how world spots map onto it')
    out.append('-- (px = (Y1 - y) * ppy, py = (X1 - x) * ppy), boss spots, and the path network (nodes, edges).')
    out.append('AetherLedger_DungeonMaps = {')
    for mid, spec in MAPS.items():
        g = build(mid, spec, att[spec['name']])
        f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
        out.append('    [%d] = {' % mid)
        out.append('        name = %s, tex = "Interface\\\\AddOns\\\\AetherLedger\\\\Media\\\\dungeon_%d",' % (lua_str(g['name']), mid))
        out.append('        texW = %d, texH = %d, w = %d, h = %d, X1 = %s, Y1 = %s, ppy = %s,' % (g['TW'], g['TH'], g['w'], g['h'], f(g['X1']), f(g['Y1']), ('%.5f' % g['ppy'])))
        out.append('        start = { %s },' % ', '.join(f(v) for v in g['start']))
        out.append('        spots = {')
        for n, l in g['spots'].items():
            out.append('            [%s] = { %s },' % (lua_str(n), ', '.join('{ %s }' % ', '.join(f(v) for v in s) for s in l)))
        out.append('        },')
        out.append('        extra = { %s },' % ', '.join('[%s] = { %s }' % (lua_str(n), ', '.join(f(v) for v in s)) for n, s in g['extra'].items()))
        out.append('        nodes = { %s },' % ', '.join('%s,%s,%s' % (f(x), f(y), f(z)) for x, y, z in g['nodes']))
        out.append('        edges = { %s },' % ', '.join('%d,%d' % (a + 1, b + 1) for a, b in g['edges']))
        out.append('    },')
        print(spec['name'], 'tex', g['TW'], g['TH'], 'used', g['w'], g['h'], 'nodes', len(g['nodes']), 'edges', len(g['edges']))
    out.append('}')
    open(os.path.join(REPO, 'AetherLedger', 'AetherLedger_DungeonData.lua'), 'w').write('\n'.join(out) + '\n')
    print('not matched to a map id:', missing)
main()
