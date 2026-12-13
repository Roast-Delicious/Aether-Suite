"""One WoW Forever quest list from every source we have (QuestieDB merged, forever-db, DonData).

Rules (from the Dec 13 comparison, see HANDOFF.md):
- What the game showed wins: QuestieDB traces, forever-db recordings, DonData's game levels and
  players' reward picks. Then the value most sources agree on; ties go QuestieDB > forever-db > DonData.
- XP: QuestieDB traces > forever-db recorded > QuestieDB Classic table. forever-db's own Classic
  formula is used only as a marked estimate (it is 10x off on many level-60 quests).
- Reward items: forever-db recorded > union of forever-db, QuestieDB and DonData picks.
- Dungeon quests with only a Classic XP value: Classic x2, marked estimate-dungeon-x2 (see the XP code).
- Money: forever-db recorded > forever-db Classic value (marked "classic").
- Left out: quests with no name in any source (bare IDs) and DonData-only tracking flags.
Each field carries "src" (who backs the chosen value) and "game" (true if seen in game).

Also: Warcraft Wiki via wow-completionist-data (CC BY-SA 4.0, data/forever/quests), lowest priority:
it votes on min level, faction and prerequisites and adds a static level, never overrides the game.
If wiki-backed values ship, credit Warcraft Wiki and wow-completionist-data (CC BY-SA 4.0).

Run from a folder with qdb.json, qdb2.json, fdb_base.json, fdb_full.json, don.json, don_extra.json:
    python3 -I merge.py   -> merged.json, merged_report.json
"""
import json, re
from collections import Counter, defaultdict

QD = json.load(open('qdb2.json'))
Q = {int(k): v for k, v in QD['quests'].items()}
QBASE = {int(k) for k in json.load(open('qdb.json'))}
XPC = {int(k): v for k, v in QD['xp_classic'].items()}
XPT = {int(k): v for k, v in QD['xp_traces'].items()}
FB = json.load(open('fdb_base.json'))
SRC = json.load(open('fdb_full.json'))['src']
D = {int(k): v for k, v in json.load(open('don.json')).items()}
DX = json.load(open('don_extra.json'))

def row(v, n):
    if isinstance(v, dict): return [v.get(str(j + 1)) for j in range(n)]
    return (list(v) + [None] * n)[:n]
FQ = {int(k): row(v, 3) for k, v in FB['quest'].items()}
FX = {int(k): v for k, v in FB['qx'].items()}
QRW = {int(k): row(v, 4) for k, v in FB['qrw'].items()}
QINFO = {int(k): v for k, v in FB['qinfo'].items()}
FFLAG = {int(k): v for k, v in FB['qflag'].items()}
GONE = {int(k) for k in FB['qgone']}
NOCLIENT = {int(k) for k in FB['qnoclient']}
FREW = defaultdict(set)
for it, qs in FB['rew'].items():
    for q in qs: FREW[int(q)].add(int(it))
NAMES = SRC['_names']; BIT = {v: int(k) for k, v in NAMES.items()}
SQ = {int(k): v for k, v in SRC['quest'].items()}
def has(i, n): return bool(SQ.get(i, 0) >> BIT[n] & 1)
GL = {int(k): v for k, v in DX['GAME_LEVELS'].items()}
COLL = {int(k): v for k, v in DX['COLLECTION_FILLED'].items()}
LREW = {int(k): v for k, v in DX['LEARNED_REWARDS'].items()}
NOTHERE = {int(k) for k in DX['EXTRA_NOT_HERE']}
import glob, os
WDIR = os.environ.get('WIKI_DIR', '/tmp/src/wcd/data/forever/quests')
W = {}
for fn in sorted(glob.glob(WDIR + '/*.json')):
    for r in json.load(open(fn))['records']: W[r['id']] = r
def wiki_pre(i):
    r = W.get(i)
    if not r or not isinstance(r.get('prerequisites'), dict) or r['prerequisites'].get('basis') in (None, 'none'): return None
    flat = []
    for x in r['prerequisites'].get('required') or []:   # AND of OR-groups: [[a, b], [c]]
        flat += x if isinstance(x, list) else [x]
    t = tuple(sorted({x for x in flat if isinstance(x, int)}))
    return t or None                         # an empty wiki list means "not written up", not "none"
def wiki_fac(i):
    return {'Alliance': 'A', 'Horde': 'H'}.get((W.get(i) or {}).get('faction'))

ORDER = ['questie', 'foreverdb', 'dondata', 'wiki']
def pick(cands, game=()):
    """cands: list of (source, value); game: list of (source, value) seen in game.
    Returns (value, sources agreeing, seen_in_game)."""
    game = [(s, v) for s, v in game if v not in (None, '', 0)]
    if game:
        c = Counter(v for _, v in game)
        v = c.most_common(1)[0][0]
        agree = [s for s, x in game if x == v] + [s for s, x in cands if x == v]
        return v, agree, True
    cands = [(s, v) for s, v in cands if v not in (None, '')]
    if not cands: return None, [], False
    c = Counter(v for _, v in cands)
    top = max(c.values())
    for s in ORDER + [s for s, _ in cands]:
        for s2, v in cands:
            if s2 == s and c[v] == top:
                return v, [x for x, y in cands if y == v], False
    return None, [], False

def strip(s): return re.sub(r'\s*(\(\d+/\d+\)|\[[^\]]*\])\s*', ' ', s or '').strip() or None
def faction_of_mask(m):
    if not m: return None
    m = int(m) & 0xFFFF
    a, h = bool(m & 77), bool(m & 178)
    return 'A' if a and not h else 'H' if h and not a else 'AH' if a and h else None
def faction_of_flag(f):
    if not f: return None
    a, h = 'A' in f, 'H' in f
    return 'A' if a and not h else 'H' if h and not a else None
def tracking_flag(i):
    v = D.get(i)
    return v and i not in Q and i not in FQ and (len(v['name'] or '') > 45 or re.search(r'trigger|todo|completed at', v['name'] or '', re.I))

ids = (set(Q) | set(FQ) | set(D)) - GONE
out, dropped = {}, Counter()
for i in sorted(ids):
    q, f, d = Q.get(i), FQ.get(i), D.get(i)
    if tracking_flag(i): dropped['DonData tracking flag'] += 1; continue
    name, nsrc, _ = pick([('questie', q and q['name']), ('foreverdb', f and f[0]), ('dondata', d and strip(d['name']))])
    if not name: dropped['no name in any source'] += 1; continue
    e = {'name': name, 'src': {'name': nsrc}}
    present = [s for s, x in (('questie', q), ('foreverdb', f), ('dondata', d), ('wiki', W.get(i))) if x]
    e['in'] = present
    # quest level
    g = []
    if i in GL and 'l' not in COLL.get(i, ''): g.append(('dondata-game', GL[i]))
    if i in XPT: g.append(('questie-traces', XPT[i][0]))
    if QINFO.get(i, {}).get('lv'): g.append(('foreverdb-recorded', QINFO[i]['lv']))
    w = W.get(i)
    e['level'], e['src']['level'], e['game_level'] = pick([('questie', q and q['level']), ('foreverdb', f and f[1]), ('wiki', w and w['level'])], g)
    # minimum level
    e['minLevel'], e['src']['minLevel'], _ = pick([('questie', q and q['minLevel']), ('foreverdb', f and f[2]), ('dondata', d and d['level']), ('wiki', w and w['min_level'])])
    # faction
    fx = FX.get(i, {})
    e['faction'], e['src']['faction'], _ = pick([('questie', q and faction_of_mask(q['races'])),
                                                ('foreverdb', faction_of_flag(FFLAG.get(i)) or faction_of_mask(fx.get('1'))),
                                                ('dondata', d and d['faction'] if d and d['faction'] in ('A', 'H') else None),
                                                ('wiki', wiki_fac(i))])
    # prerequisites: QuestieDB merged (incl. relation traces), then forever-db, then DonData
    qp = sorted(set(q['preSingle']) | set(q['preGroup'])) if q else None
    fp = sorted(set(fx.get('3') or []) | set(fx.get('4') or [])) if i in FX else None
    dp = sorted(d['prereqs']) if d else None
    pv, ps, _ = pick([('questie', tuple(qp) if qp is not None else None), ('foreverdb', tuple(fp) if fp is not None else None),
                      ('dondata', tuple(dp) if dp is not None else None), ('wiki', wiki_pre(i))])
    e['prereqs'] = list(pv) if pv is not None else []
    e['src']['prereqs'] = ps
    if d and dp is not None and qp is not None and set(dp) != set(qp) and dp:
        e['prereqs_dondata'] = dp                  # kept for review: AllTheThings' chain differs
    wpre = wiki_pre(i)
    if wpre and set(wpre) != set(e['prereqs']):
        e['prereqs_wiki'] = list(wpre)             # kept for review: Warcraft Wiki lists another chain
    e['next'] = q and q['next'] or fx.get('7') or None
    e['exclusive'] = (q and q['excl']) or fx.get('5') or []
    # XP
    if i in XPT: e['xp'], e['src']['xp'] = XPT[i][1], 'questie-traces'
    elif QINFO.get(i, {}).get('xb'): e['xp'], e['src']['xp'] = QINFO[i]['xb'], 'foreverdb-recorded'
    elif i in XPC and d and d.get('dungeon'):
        # Forever roughly doubled XP for quests done in dungeons: forever-db's in-game recordings of 22
        # such quests give 1.8-2.06x the Classic value (median 2.0, Dec 13); QuestieDB has no traces for them
        e['xp'], e['src']['xp'] = int(round(XPC[i][1] * 2 / 5.0) * 5), 'estimate-dungeon-x2'
    elif i in XPC: e['xp'], e['src']['xp'] = XPC[i][1], 'questie-classic'
    elif i in QRW and QRW[i][1] and (e['level'] or 0) < 60: e['xp'], e['src']['xp'] = QRW[i][1], 'foreverdb-estimate'
    # money
    if 'm' in QINFO.get(i, {}): e['money'], e['src']['money'] = QINFO[i]['m'], 'foreverdb-recorded'
    elif i in QRW and QRW[i][0]: e['money'], e['src']['money'] = QRW[i][0], 'foreverdb-classic'
    # reward items
    inf = QINFO.get(i, {})
    if 'ch' in inf or 'rw' in inf:
        e['choice'], e['fixed'] = sorted(inf.get('ch') or []), sorted(inf.get('rw') or [])
        e['src']['items'] = 'foreverdb-recorded'
    else:
        picked = set()
        for items in (LREW.get(i) or {}).values(): picked |= {int(x) for x in items}
        allitems = FREW.get(i, set()) | set(q['rewItems'] if q else []) | picked
        if allitems:
            ch = set(QRW[i][2] or []) if i in QRW else set()
            fixed = set(QRW[i][3] or []) if i in QRW else set()
            e['choice'] = sorted((allitems & ch) | (picked - fixed))
            e['fixed'] = sorted(allitems & fixed - set(e['choice']))
            rest = sorted(allitems - set(e['choice']) - set(e['fixed']))
            if rest: e['items'] = rest            # source doesn't say choice or fixed
            e['src']['items'] = [s for s, x in (('foreverdb', FREW.get(i)), ('questie', q and q['rewItems']),
                                                ('dondata-picked', picked)) if x]
            e['items_seen_in_game'] = sorted(picked)
    # status
    flags = []
    if i in NOCLIENT: flags.append('not in Forever client')
    if i in NOTHERE: flags.append('giver never offers it (players)')
    if not (i in SQ and any(has(i, n) for n in ('vmangos', 'cmangos', 'pfquest'))): flags.append('forever-new')
    if q and i not in QBASE and q['layers'] == ['delta']: flags.append('Wowhead-derived only')
    if flags: e['flags'] = flags
    out[i] = e

json.dump(out, open('merged.json', 'w'), separators=(',', ':'))
def count(k, cond=lambda e: True): return sum(1 for e in out.values() if k in e and cond(e))
rep = dict(
    quests=len(out), dropped=dict(dropped),
    by_presence=dict(Counter('+'.join(e['in']) for e in out.values())),
    forever_new=sum(1 for e in out.values() if 'forever-new' in e.get('flags', [])),
    not_in_client=sum(1 for e in out.values() if 'not in Forever client' in e.get('flags', [])),
    level_seen_in_game=sum(1 for e in out.values() if e['game_level']),
    xp=dict(Counter(e['src'].get('xp', 'none') for e in out.values())),
    money=dict(Counter(e['src'].get('money', 'none') for e in out.values())),
    reward_items=dict(any=count('src', lambda e: 'items' in e['src']),
                      recorded=sum(1 for e in out.values() if e['src'].get('items') == 'foreverdb-recorded'),
                      picked_in_game=sum(1 for e in out.values() if e.get('items_seen_in_game')),
                      unlabelled=count('items')),
    prereq_review=count('prereqs_dondata'), prereq_review_wiki=count('prereqs_wiki'),
    chains_confirmed_by_wiki=sum(1 for e in out.values() if 'wiki' in (e['src'].get('prereqs') or [])),
    single_source=sum(1 for e in out.values() if len(e['in']) == 1),
)
json.dump(rep, open('merged_report.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
