# Class quests you haven't picked up come back now and then (user Dec 29 07:43).
# Mousse: a Tauren shaman whose Call of Earth popped up once, at level 4.
src = open('ledger_rank_quest_test.py').read()
exec(src.split("def special(")[0])
L.execute(r'''KIND = "second"; WANT = "classQuests"; AetherHub_Profile.Get = function() return { level = LEVEL, professions = {} } end
AetherHub_Profile.Interest = function(k) return k == WANT end; AetherHub_Profile.Wants = nil
UnitName = function() return "Mousse" end; UnitClass = function() return "Shaman", "SHAMAN", 7 end; UnitRace = function() return "Tauren", "Tauren", 6 end; UnitFactionGroup = function() return "Horde" end
SEC = 1000000; GetServerTime = function() return SEC end
MAP = 1454; WORLD = { [1454] = { 0, 0 }, [1411] = { 1000, 0 }, [1412] = { 5000, 0 }, [1426] = { 1, 1, 0 }, [2521] = { 90000, 0 } }
CreateVector2D = function(a, b) return { x = a, y = b } end
C_Map.GetBestMapForUnit = function() return MAP end; C_Map.GetPlayerMapPosition = function() return { x = .5, y = .5, GetXY = function() return .5, .5 end } end
C_Map.GetWorldPosFromMapPos = function(m, v) local w = WORLD[m] or { 70000, 0 }; return 1, { x = w[1] + v.x, y = w[2] + v.y } end
C_Map.GetMapInfo = function(m) return { name = ({ [1411] = "Durotar", [1412] = "Mulgore", [1454] = "Orgrimmar" })[m] or ("Zone" .. m), mapType = 3, parentMapID = 1414 } end
TEXTS, GOS = {}, {}; local mk = CreateFrame
CreateFrame = function(...) local o = mk(...); o.CreateFontString = function() local t = mk("x"); t.SetText = function(_, s) t.text = s; if s and s ~= "" then TEXTS[#TEXTS + 1] = s end end; return t end
  local ss = o.SetScript; o.SetText = function(s, x) s.label = x end; o.SetScript = function(s, k, f) s.scr = s.scr or {}; s.scr[k] = f; if ss then ss(s, k, f) end end; GOS[#GOS + 1] = o; return o end
AetherLedgerDB = { told = { ["Mousse"] = { ["q:1516"] = true, ["q:1519"] = true } } }
AetherLedger_Travel = AetherLedger_Travel or {}; AetherLedger_Travel.Start = function(d) GONE = d end''')
L.execute('for k in pairs(AetherLedgerDB.told) do KEYED = k end')
def says(level=None, secs=0):
    if level: L.execute('LEVEL = %d' % level)
    L.execute('SEC = SEC + %d; TEXTS = {}; AetherLedger_Suggest(false)' % secs); return "\n".join(t for t in L.eval('TEXTS').values() if 'Earth' in t or 'Fire' in t or 'picked up' in t or 'New class' in t)
L.execute('for _, k in ipairs({ "Mousse", "Mousse-" .. ((GetRealmName and GetRealmName()) or "") }) do AetherLedgerDB.told[k] = { ["q:1516"] = true, ["q:1519"] = true } end')
t = says(8)
check("A class quest you haven't picked up yet:" in t, "told once at level 4, still not taken: it comes back")
check(t.count("Call of Earth") == 1 and "Durotar" in t and "Mulgore" not in t, "one row, the nearer giver: Durotar from Orgrimmar   (%s)" % t.split("\n")[-1])
q = L.eval('AetherLedger_API.ClassQuests()'); check(len(list(q.values())) == 1 and (q[1].name, q[1].giver, q[1].map) == ("Call of Earth", "Canaga Earthcaller", 1411), "the tracker gets it too, one line")
check(says() == "", "not again right away"); check(says(secs=3600) == "", "nor an hour later"); check("Call of Earth" in says(secs=3601), "two hours later: again")
check("Call of Earth" in says(9), "a new level: again"); check(says() == "", "...once")
L.execute('for _, o in ipairs(GOS) do if o.scr and o.scr.OnClick and o.label == "Go" then ROW = ROW or o end end; ROW.scr.OnClick(ROW, "LeftButton")')
check(L.eval('GONE and GONE.map') == 1411, "Go: directions to Canaga Earthcaller")
L.execute('LEVEL = 11'); check("Call of Earth" in says(11), "still not taken at 11: again")
L.execute('ROW.scr.OnClick(ROW, "RightButton")'); check(L.eval('#AetherLedger_API.ClassQuests()') == 1, "...and its line under the tracker goes (Call of Fire's stays)")
t = says(12, 99999); check("Call of Earth" not in t, "right-click on Go: no more reminders for it"); check("Call of Fire" in t, "...others still come")
L.execute('WANT = "none"; for _, b in pairs(AetherLedgerDB.again) do for _, q in pairs(b) do q.stop = nil end end'); check(says(13, 99999) == "", "Class quests off in the Hub: quiet")
L.execute('WANT = "classQuests"; AetherLedgerDB.told, AetherLedgerDB.again = {}, {}'); t = says(4); check("New class" in t and "haven't" not in t, "a new shaman at 4: the first time says it's new")
L.execute('UnitRace = function() return "Skyborne", "Skyborne", 95 end; LEVEL = 3; AetherLedger_API.Special(); LEVEL = 4')
kinds = [L.eval('AetherLedger_Data[%d][16]' % q) for q in (92466, 92467, 92468)]; check(kinds == ['c'] * 3, "the Skyborne's Call of Earth counts as a class quest too")
# picked up, then the next part
src2 = open('/home/claude/brand/AetherLedger/AetherLedger.lua').read()
check("if ok and on then return false end" in src2, "in your log: not listed, so no reminder (Available)")
ks = L.eval('AetherLedger_API.ClassQuests()'); L.execute('UnitRace = function() return "Tauren", "Tauren", 6 end; AetherLedgerDB.told, AetherLedgerDB.again = {}, {}'); says(10)
names = [q.name for q in L.eval('AetherLedger_API.ClassQuests()').values()]; check(sorted(names) == ["Call of Earth", "Call of Fire"], "level 10: one Call of Fire, not the lead-in and its first part too   %s" % names)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
