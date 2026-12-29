# Trainers without "Trainer" in their title (found Dec 29 in Mousse's Bloodhoof
# screenshot: no Cook, Fisherman, or Skinner). The real built-in NPC list, and
# the addon's own Classify.
import sys
from lupa.lua51 import LuaRuntime
B = '/home/claude/brand/AetherPathfinder/'; src = open(B + 'AetherPathfinder.lua').read(); L = LuaRuntime(); bad = 0
a = src.index('local PROFESSIONS = {'); b = src.index('-- SAVED DATA'); chunk = src[a:src.rindex('\n', 0, src.rindex('-- =====', 0, b))]
L.execute(chunk + '\n_G.Classify = Classify'); L.execute(open(B + 'AetherPathfinder_Data.lua').read())
C = L.globals().Classify
def expect(label, got, want):
    global bad; good = got == want; bad += not good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
one = lambda sub, flags=None: (C(sub, flags) or (None,))[0] if isinstance(C(sub, flags), tuple) else C(sub, flags)
blood = {e[2]: one(e[3], e[4]) for e in L.globals().AetherPathfinder_Seed[1412].values()}
expect("Bloodhoof: cook, fisherman, skinner, and first aid are trainers", [blood[n] for n in ("Pyall Silentstride", "Uthan Stillwater", "Yonn Deepcut", "Vira Younghoof")], ["prof"] * 4)
expect("...the fishing supplies aren't, nor is the shaman trainer a profession's", (blood["Harn Longcast"], blood["Narm Skychaser"]), ("supplies", "classtrainer"))
prof = ("alchem", "blacksmith", "armorsmith", "weaponsmith", "enchant", "engineer", "herbalis", "leatherwork", "mining", "miner", "skinn", "tailor", "cook", "fishing", "fisherman", "first aid")
missed = [(e[2], e[3]) for l in L.globals().AetherPathfinder_Seed.values() for e in l.values() if e[4] % 32 >= 16 and any(w in (e[3] or "").lower() for w in prof) and one(e[3], e[4]) != "prof"]
expect("no profession trainer in the whole list is missed", missed, [])
wrong = [e[3] for l in L.globals().AetherPathfinder_Seed.values() for e in l.values() if e[4] % 32 < 16 and "suppl" in (e[3] or "").lower() and one(e[3], e[4]) == "prof"]
expect("no supplier became one", wrong, [])
expect("a fisherman who doesn't train: still not a trainer", one("Fisherman", 0) != "prof", True)
print("FAILED" if bad else "PASS"); sys.exit(bad)
