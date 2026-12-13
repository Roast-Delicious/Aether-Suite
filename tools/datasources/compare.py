"""Three-way comparison of WoW Forever quest data: QuestieDB, forever-db, DonData.
Inputs (made by load_qdb.py, load_fdb.py, load_don.py): qdb.json, fdb_base.json, fdb_full.json,
don.json, don_extra.json. Writes results.json and prints a report."""
import json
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

NAMES = SRC['_names']
BIT = {v: int(k) for k, v in NAMES.items()}
def fq_row(v):
    if isinstance(v, dict): return [v.get('1'), v.get('2'), v.get('3')]
    return (list(v) + [None, None, None])[:3]
FQ = {int(k): fq_row(v) for k, v in FB['quest'].items()}
FX = {int(k): v for k, v in FB['qx'].items()}
GONE = {int(k) for k in FB['qgone']}
NOCLIENT = {int(k) for k in FB['qnoclient']}
def row(v, n):
    if isinstance(v, dict): return [v.get(str(j + 1)) for j in range(n)]
    return (list(v) + [None] * n)[:n]
QRW = {int(k): row(v, 4) for k, v in FB['qrw'].items()}
QINFO = {int(k): v for k, v in FB['qinfo'].items()}
SQ = {int(k): v for k, v in SRC['quest'].items()}
GL = {int(k): v for k, v in DX['GAME_LEVELS'].items()}
COLL = {int(k): v for k, v in DX['COLLECTION_FILLED'].items()}
LREW = {int(k): v for k, v in DX['LEARNED_REWARDS'].items()}
LPRE = {int(k): v for k, v in DX['LEARNED_PREREQS'].items()}
NOTHERE = {int(k) for k in DX['EXTRA_NOT_HERE']}

def has(qid, name):
    return bool(SQ.get(qid, 0) >> BIT[name] & 1)
CLASSIC = ('vmangos', 'cmangos', 'pfquest')
def is_classic(qid):
    return any(has(qid, n) for n in CLASSIC)

R = {}
out = []
def p(*a):
    s = ' '.join(str(x) for x in a); out.append(s); print(s)

# ---------- 1. coverage ----------
q, f, d = set(Q), set(FQ) - GONE, set(D)
R['counts'] = dict(questie=len(q), foreverdb=len(f), foreverdb_gone=len(GONE & set(FQ)), dondata=len(d))
venn = Counter()
for i in q | f | d:
    venn[('Q' if i in q else '') + ('F' if i in f else '') + ('D' if i in d else '')] += 1
R['venn'] = dict(venn)
p('== coverage', R['counts']); p('venn', dict(sorted(venn.items())))

# Forever-new quests: no Classic server database has them
fnew = {i for i in q | f | d if not (i in SQ and is_classic(i))}
vn = Counter(('Q' if i in q else '') + ('F' if i in f else '') + ('D' if i in d else '') for i in fnew)
R['venn_forever_new'] = dict(vn)
p('forever-new quests', len(fnew), dict(sorted(vn.items())))

# where forever-db's quests come from
prov = Counter()
for i in f:
    s = SQ.get(i, 0)
    key = '+'.join(n for n in ('questie', 'att') if has(i, n)) or '-'
    key += ' | classic' if is_classic(i) else ''
    prov[key] += 1
R['fdb_provenance'] = dict(prov)
p('forever-db provenance', dict(prov.most_common()))
only_att_f = [i for i in f if has(i, 'att') and not has(i, 'questie') and not is_classic(i)]
R['fdb_forever_new_from_att_only'] = len(only_att_f)

# what DonData's ATT part adds that QuestieDB lacks
d_not_q = sorted(d - q)
R['d_not_q'] = len(d_not_q)
R['d_not_q_classic'] = sum(1 for i in d_not_q if i in SQ and is_classic(i))
R['d_not_q_in_noclient'] = sum(1 for i in d_not_q if i in NOCLIENT)
q_not_d = sorted(q - d)
R['q_not_d'] = len(q_not_d)

# ---------- 2. names ----------
def norm(s): return (s or '').strip().lower()
nm = Counter(); nm_ex = []
for i in q & f & d:
    a, b, c = norm(Q[i]['name']), norm(FQ[i][0]), norm(D[i]['name'])
    if a == b == c: nm['all agree'] += 1
    elif a == b: nm['DonData differs'] += 1; nm_ex.append(('D', i, Q[i]['name'], D[i]['name']))
    elif a == c: nm['forever-db differs'] += 1; nm_ex.append(('F', i, Q[i]['name'], FQ[i][0]))
    elif b == c: nm['QuestieDB differs'] += 1; nm_ex.append(('Q', i, Q[i]['name'], FQ[i][0]))
    else: nm['all differ'] += 1
R['names'] = dict(nm); R['names_examples'] = nm_ex[:40]
p('== names (in all 3)', dict(nm))

# ---------- 3. levels ----------
# reference: the level the game itself showed (DonData GAME_LEVELS, minus the ones filled from a page collection)
ref = {i: v for i, v in GL.items() if 'l' not in COLL.get(i, '')}
lv = Counter(); lv_ex = defaultdict(list)
for i, g in ref.items():
    ql = Q.get(i, {}).get('level'); fl = FQ[i][1] if i in FQ else None
    if ql is None and fl is None: continue
    key = ('Q=' + ('ok' if ql == g else 'x' if ql is not None else '-')) + ' F=' + ('ok' if fl == g else 'x' if fl is not None else '-')
    lv[key] += 1
    if ql is not None and ql != g: lv_ex['Q'].append((i, Q[i]['name'], ql, fl, g))
    if fl is not None and fl != g: lv_ex['F'].append((i, FQ[i][0], ql, fl, g))
R['quest_level_vs_game'] = dict(lv)
R['quest_level_examples'] = {k: v[:30] for k, v in lv_ex.items()}
p('== quest level vs the game (DonData GAME_LEVELS,', len(ref), 'quests)', dict(lv.most_common()))
diffs = [abs(x[2] - x[4]) for x in lv_ex['Q'] if x[2] is not None]
R['quest_level_q_diff_hist'] = dict(Counter(min(d_, 6) for d_ in diffs))
p('QuestieDB level off by (6=6+)', dict(sorted(R['quest_level_q_diff_hist'].items())))
# who is right when Q and F disagree
qf = Counter()
for i, g in ref.items():
    ql = Q.get(i, {}).get('level'); fl = FQ[i][1] if i in FQ else None
    if ql is not None and fl is not None and ql != fl:
        qf['Q right' if ql == g else 'F right' if fl == g else 'neither'] += 1
R['q_vs_f_level_disagree'] = dict(qf); p('when Q and F levels disagree:', dict(qf))

# minimum level: no game reference; agreement only
ml = Counter(); ml_ex = []
for i in q & f & d:
    a, b, c = Q[i]['minLevel'], FQ[i][2], D[i]['level']
    vals = [a, b, c]
    if a == b == c: ml['all agree'] += 1
    elif a == b: ml['DonData differs'] += 1; ml_ex.append((i, Q[i]['name'], a, b, c))
    elif a == c: ml['forever-db differs'] += 1
    elif b == c: ml['QuestieDB differs'] += 1
    else: ml['all differ'] += 1
R['min_level'] = dict(ml); R['min_level_examples'] = ml_ex[:30]
p('== min level (in all 3)', dict(ml))

# ---------- 4. chains ----------
def qpre(i):
    v = Q.get(i)
    return set(v['preSingle']) | set(v['preGroup']) if v else None
def fpre(i):
    x = FX.get(i)
    if x is None: return None
    return set(x.get('3') or []) | set(x.get('4') or [])
def dpre(i):
    v = D.get(i)
    return set(v['prereqs']) if v else None
ch = Counter(); ch_ex = defaultdict(list)
for i in q & f & d:
    a, b, c = qpre(i), fpre(i), dpre(i)
    if a == b == c: ch['all agree'] += 1
    elif a == b: ch['DonData differs'] += 1; ch_ex['D'].append((i, Q[i]['name'], sorted(a), sorted(c)))
    elif a == c: ch['forever-db differs'] += 1; ch_ex['F'].append((i, Q[i]['name'], sorted(a), sorted(b)))
    elif b == c: ch['QuestieDB differs'] += 1; ch_ex['Q'].append((i, Q[i]['name'], sorted(a), sorted(b)))
    else: ch['all differ'] += 1; ch_ex['all'].append((i, Q[i]['name'], sorted(a), sorted(b), sorted(c)))
R['prereqs'] = dict(ch); R['prereq_examples'] = {k: v[:30] for k, v in ch_ex.items()}
p('== prerequisites (in all 3)', dict(ch))
# learned in game (DonData players): quest turned in right before this one was offered
lp = Counter()
for i, pre in LPRE.items():
    pre = set(pre)
    for name, fn in (('Q', qpre), ('F', fpre), ('D', dpre)):
        s = fn(i)
        if s is None: lp[name + ' no quest'] += 1
        elif pre & s: lp[name + ' has it'] += 1
        elif not s: lp[name + ' no prereq listed'] += 1
        else: lp[name + ' lists another'] += 1
R['learned_prereqs'] = dict(lp); R['learned_prereqs_n'] = len(LPRE)
p('learned prereqs (DonData players)', len(LPRE), dict(sorted(lp.items())))

# ---------- 5. rewards ----------
qrew = {i: set(v['rewItems']) for i, v in Q.items() if v['rewItems']}
frew = defaultdict(set)
for it, qs in FB['rew'].items():
    for qq in qs: frew[int(qq)].add(int(it))
fqrw_items = {}
for i, v in QRW.items():
    s = set((v[2] or []) if len(v) > 2 else []) | set((v[3] or []) if len(v) > 3 else [])
    if s: fqrw_items[i] = s
R['reward_item_coverage'] = dict(questie=len(qrew), foreverdb_rew=len(frew), foreverdb_qrw=len(fqrw_items),
                                 dondata_learned=len(LREW))
p('== reward items: quests covered', R['reward_item_coverage'])
ri = Counter(); ri_ex = []
for i in set(qrew) & set(frew):
    if qrew[i] == frew[i]: ri['same'] += 1
    elif qrew[i] < frew[i]: ri['forever-db has more'] += 1; ri_ex.append((i, Q[i]['name'], sorted(qrew[i]), sorted(frew[i])))
    elif qrew[i] > frew[i]: ri['QuestieDB has more'] += 1
    else: ri['different'] += 1; ri_ex.append((i, Q[i]['name'], sorted(qrew[i]), sorted(frew[i])))
R['reward_items_q_vs_f'] = dict(ri); R['reward_items_q_vs_f_examples'] = ri_ex[:30]
p('reward items Q vs F (both have)', dict(ri))
# check against what players picked in game (DonData)
lr = Counter(); lr_ex = []
for i, byclass in LREW.items():
    seen = set()
    for c, items in byclass.items():
        seen |= {int(x) for x in items}
    for name, src_ in (('Q', qrew), ('F', frew)):
        s = src_.get(i)
        if not s: lr[name + ' none listed'] += 1
        elif seen <= s: lr[name + ' all picked items listed'] += 1
        else:
            lr[name + ' misses a picked item'] += 1
            if name == 'Q': lr_ex.append((i, Q.get(i, {}).get('name') or FQ.get(i, ['?'])[0], sorted(seen - s)))
R['picked_rewards_check'] = dict(lr); R['picked_rewards_examples'] = lr_ex[:30]
p('picked rewards (DonData players,', len(LREW), 'quests)', dict(sorted(lr.items())))

# XP / money: forever-db only. Classic server numbers vs what the game gave in Forever
xpc = []; mc = []
for i, e in QINFO.items():
    if i not in QRW: continue
    cls = None
    # forever-db overwrote qrw with the recorded numbers: Classic values must come from the source; use the
    # recorded vs Classic difference only where the merge kept the Classic one in qinfo history - not stored.
R['xp_money'] = dict(qrw_total=len(QRW), recorded_in_game=len(QINFO),
                     recorded_xp=sum(1 for e in QINFO.values() if e.get('xb')),
                     recorded_money=sum(1 for e in QINFO.values() if 'm' in e),
                     recorded_items=sum(1 for e in QINFO.values() if 'ch' in e or 'rw' in e))
p('== XP/money (forever-db only)', R['xp_money'])
xp_new = sum(1 for i in fnew if i in QRW and QRW[i][1])
R['xp_money']['forever_new_with_xp'] = xp_new
R['xp_money']['forever_new_total'] = len(fnew & f)


# QuestieDB layers: where its Forever quests come from
lay = Counter()
for i, v in Q.items():
    L_ = set(v['layers'])
    if i in QBASE: lay['converted Classic base'] += 1
    elif 'delta' in L_: lay['new: Wowhead-derived delta' + (' + traces' if 'traces' in L_ else '')] += 1
    elif 'traces' in L_: lay['new: traces only'] += 1
    else: lay['new: authored only'] += 1
R['questie_layers'] = dict(lay); p('QuestieDB layers', dict(lay.most_common()))
newq = [i for i in Q if i not in QBASE]
R['questie_new_traced'] = sum(1 for i in newq if 'traces' in Q[i]['layers'])
R['questie_new_delta_only'] = sum(1 for i in newq if 'delta' in Q[i]['layers'] and 'traces' not in Q[i]['layers'])

# XP: QuestieDB traces (Forever play) vs forever-db (Classic formula, or recorded) vs QuestieDB Classic table
xpcmp = Counter(); xp_ex = []; xp_ratio = []
for i, (tl, tx) in XPT.items():
    if i not in QRW or not QRW[i][1]: xpcmp['forever-db has no XP'] += 1; continue
    fx = QRW[i][1]; rec = bool(QINFO.get(i, {}).get('xb'))
    tag = 'recorded' if rec else 'classic'
    if fx == tx: xpcmp[tag + ': same'] += 1
    elif abs(fx - tx) <= max(10, 0.03 * tx): xpcmp[tag + ': within 3%'] += 1
    else:
        xpcmp[tag + ': differs'] += 1
        xp_ex.append((i, Q.get(i, {}).get('name') or FQ.get(i, ['?'])[0], tl, tx, fx, tag)); xp_ratio.append(fx / tx)
R['xp_traces_vs_fdb'] = dict(xpcmp); R['xp_examples'] = sorted(xp_ex, key=lambda e: -abs(e[4] - e[3]))[:40]
p('== XP: QuestieDB traces', len(XPT), 'vs forever-db', dict(sorted(xpcmp.items())))
cc = Counter()
for i, (tl, tx) in XPT.items():
    if i in XPC:
        cx = XPC[i][1]
        cc['same' if cx == tx else 'within 3%' if abs(cx - tx) <= max(10, .03 * tx) else 'differs'] += 1
    else: cc['no Classic value (Forever-new)'] += 1
R['xp_traces_vs_classic'] = dict(cc); p('XP traces vs Classic table', dict(cc))
lvl_t = Counter()
for i, (tl, tx) in XPT.items():
    g = ref.get(i)
    if g is not None: lvl_t['trace level = game level' if tl == g else 'trace level differs'] += 1
R['trace_level_vs_game'] = dict(lvl_t); p('trace quest level vs DonData game level', dict(lvl_t))

# ---------- 6. named Forever quests ----------
def find(name):
    hits = []
    for src_, data, get in (('Q', Q, lambda v: v['name']), ('F', FQ, lambda v: v[0]), ('D', D, lambda v: v['name'])):
        for i, v in data.items():
            if norm(get(v)) == norm(name): hits.append((src_, i))
    return hits
R['named'] = {n: find(n) for n in ['Carnage', 'Bring Back a Bang', 'Gleaning Our Future']}
p('== named Wetlands quests', R['named'])
json.dump(R, open('results.json', 'w'), indent=1, default=list)
