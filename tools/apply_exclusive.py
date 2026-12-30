"""Questie's corrections (QuestieDB Forever: src/corrections) hold "exclusiveTo"
and "breadcrumbForQuestId" fixes that the compiled quest DB we extract from
doesn't have. Without them a breadcrumb stays offered after you've done the
quest it leads to (user, Dec 10: Gakin's Summons 1717, a lead-in to Devourer
of Souls 1716). This merges them into AetherLedger_Data.lua's NOT_WITH field
(15th): a quest isn't offered once any quest listed there is done or taken.
Usage: python3 tools/apply_exclusive.py /tmp/qdb"""
import re, sys, glob
root = sys.argv[1] if len(sys.argv) > 1 else "/tmp/qdb"
files = (glob.glob(root + "/src/corrections/Forever/*Quest*.lua")
         + glob.glob(root + "/src/corrections/Forever/legacy/classicQuestFixes.lua")
         + glob.glob(root + "/src/corrections/Forever/generated/*Quest*.lua"))
# Lead-ins Questie doesn't mark: "go and see X", pointless once X's quest is
# taken or done. 94007 sends a Skyborne hunter to Quel'ana Quickgale, who gives
# 94978 (user Dec 30: Toast had done the whole chain and was still sent to it).
add = {94007: {94978}}
for f in files:
    cur = None
    for line in open(f, encoding="utf-8"):
        s = line.strip()
        if s.startswith("--"): continue
        m = re.match(r"\[(\d+)\]\s*=\s*\{", s)
        if m: cur = int(m.group(1)); continue
        if cur is None: continue
        m = re.match(r"\[questKeys\.exclusiveTo\]\s*=\s*\{([\d,\s]*)\}", s)
        if m:
            add.setdefault(cur, set()).update(int(x) for x in re.findall(r"\d+", m.group(1)))
        m = re.match(r"\[questKeys\.breadcrumbForQuestId\]\s*=\s*(\d+)", s)
        if m and int(m.group(1)) > 0:
            add.setdefault(cur, set()).add(int(m.group(1)))
p = "AetherLedger/AetherLedger_Data.lua"
src = open(p, encoding="utf-8", newline="").read()
changed = 0
def fix(m):
    global changed
    qid, body = int(m.group(1)), m.group(2)
    if qid not in add: return m.group(0)
    # split top-level fields
    fields, depth, buf, q = [], 0, "", False
    for ch in body:
        if ch == '"' : q = not q
        if not q and ch == "{": depth += 1
        if not q and ch == "}": depth -= 1
        if ch == "," and depth == 0 and not q: fields.append(buf); buf = ""; continue
        buf += ch
    fields.append(buf)
    if len(fields) < 16: return m.group(0)
    have = set(int(x) for x in re.findall(r"\d+", fields[14])) if fields[14] != "nil" else set()
    new = have | add[qid]
    new.discard(qid)
    if new == have: return m.group(0)
    fields[14] = "{" + ",".join(str(x) for x in sorted(new)) + "}"
    changed += 1
    return "[%d]={%s}," % (qid, ",".join(fields))
src = re.sub(r"^\[(\d+)\]=\{(.*)\},$", fix, src, flags=re.M)
open(p, "w", encoding="utf-8", newline="").write(src)
print("corrections with exclusive/breadcrumb:", len(add), "quests changed:", changed)
