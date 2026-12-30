"""Class quests that only send you to someone ("go and see X"): once X's own
quest is taken or done, the errand is pointless, so it isn't offered (user Dec
30 08:10: "the ledger should check whether the next quest in the chain was
picked up and skip it"). Most sources don't say which quest comes next, so it's
worked out: an errand has nothing to do on the way, needs no other quest, no
quest needs it, and ends at someone other than its giver; what comes next is a
class quest that starts there, for the same class and a race in common, within
2 levels, that needs no earlier quest. Merged into AetherLedger_Data.lua's
NOT_WITH (15th field). Run after extract_ledger.py, extract_planner.py, and
apply_exclusive.py. Usage: python3 tools/mark_lead_ins.py [--write]"""
import re, sys
import lupa.lua51 as lua
P = "AetherLedger/AetherLedger_Data.lua"
L = lua.LuaRuntime(); src = open(P, encoding="utf-8", newline="").read(); L.execute(src)
L.execute(open("AetherLedger/AetherLedger_Plan.lua", encoding="utf-8").read())
D = dict(L.globals().AetherLedger_Data.items()); PLAN = L.globals().AetherLedger_Plan
T = lambda t: list(t.values()) if t else []
needed = {p for d in D.values() for p in T(d[13]) + T(d[14])}
near = lambda m, x, y, d: d[4] == m and abs(d[5] - x) < .3 and abs(d[6] - y) < .3
found, NEXT = {}, {}
for q, d in sorted(D.items()):
    p = PLAN[q]
    if d[16] != "c" or not p or p[2] != 0 or p[5] == 0 or q in needed or T(d[13]) or T(d[14]): continue
    if near(p[5], p[6], p[7], d): continue                       # ends where it starts: not an errand
    nxt = [n for n, e in D.items() if n != q and e[16] == "c" and int(e[10]) & int(d[10]) and near(p[5], p[6], p[7], e)
           and abs(e[3] - d[3]) <= 2 and not T(e[13]) and not T(e[14]) and (not d[9] or not e[9] or int(d[9]) & int(e[9]))]
    # two givers side by side (Menara and Strahad): only the one it ends at
    far = lambda n: abs(D[n][5] - p[6]) + abs(D[n][6] - p[7])
    if nxt: best = min(map(far, nxt)); nxt = [n for n in nxt if far(n) < best + .02 and D[n][7] == D[min(nxt, key=far)][7]]
    if nxt: NEXT[q] = (nxt, best)
for q in sorted(NEXT):
    d, (nxt, best) = D[q], NEXT[q]
    # an errand to an errand: what that one leads to counts too
    nxt = nxt + [m for n in nxt if n in NEXT for m in NEXT[n][0] if m not in nxt and m != q]
    new = [n for n in nxt if n not in T(d[15])]
    if nxt: print("%.2f " % best, end=""); print("%s %5d [%d] %s (%s) -> %s" % ("NEW " if new else "had ", q, d[3], d[1], d[7], ", ".join("%d %s (%s)" % (n, D[n][1], D[n][7]) for n in nxt)))
    if new: found[q] = sorted(set(T(d[15])) | set(new))
if "--write" in sys.argv:
    for q, ids in found.items():
        # fields 15 and 16 end a class quest's row: ...,<not with>,"c"},
        src, n = re.subn(r'(?m)^(\[%d\]=\{.*,)(?:nil|\{[\d,]*\})(,"c"\},?\r?)$' % q, lambda m: m.group(1) + "{" + ",".join(map(str, ids)) + "}" + m.group(2), src)
        assert n == 1, q
    open(P, "w", encoding="utf-8", newline="").write(src)
print(len(found), "errands marked" if "--write" in sys.argv else "errands to mark (--write)")
