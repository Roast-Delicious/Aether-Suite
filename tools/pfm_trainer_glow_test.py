# Trainers with something new for you glow on both maps (user Dec 28 13:50,
# look 2 of mock/npc_interest.py). Runs the real Pathfinder pins with the real
# Ledger trainer list and the Hub's real rank rule.
import sys, re, time
B = '/home/claude/brand/'
src = open('pfm_test.py').read(); exec(src.split("# Replace seed with a controlled set")[0])
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
hub = open(B + 'AetherHub/AetherHub.lua').read().replace('\r\n', '\n')
cut = lambda a, b: hub[hub.index(a):hub.index(b)]
L.execute(cut('local PROFESSIONS = {', 'local profCache') + cut('local function NextRank(prof)', '-- This character, for settings') + r'''
LEVEL, RANK, MAX, ON, TIPS = 12, 45, 75, {}, {}
RAID_CLASS_COLORS = { HUNTER = { r = .67, g = .83, b = .45 } }
KEY, PNAME, KIND = "leatherworking", "Leatherworking", "craft"
AetherHub_Profile = { PROFESSIONS = PROFESSIONS, NextRank = NextRank, Interest = function(k) return ON[k] ~= false end,
  Get = function() return { professions = { { key = KEY, name = PNAME, kind = KIND, rank = RANK, max = MAX } } } end }
UnitLevel = function() return LEVEL end; UnitRace = function() return "Orc", "Orc", 2 end; GetTime = function() return 1 end
GameTooltip.AddLine = function(_, t) TIPS[#TIPS + 1] = t end; GameTooltip.AddDoubleLine = function(_, a) TIPS[#TIPS + 1] = a end
AetherPathfinder_Seed = { [100] = {
 {1,"Rexx","Hunter Trainer",16,2,0.5,0.55}, {2,"Mage Guy","Mage Trainer",16,2,0.5,0.40}, {3,"Low","Journeyman Leatherworker",16,2,0.45,0.5},
 {4,"High","Artisan Leatherworker",16,2,0.55,0.5}, {5,"Ally","Journeyman Leatherworker",16,1,0.40,0.5}, {6,"Hides","Leatherworking Supplies",0,2,0.58,0.56},
 {7,"Sew","Journeyman Tailor",16,2,0.42,0.44}, {8,"Wings","Flight Master",8,2,0.60,0.44} } }
''')
for f in ('AetherPathfinder/AetherPathfinder_Arrange.lua', 'AetherPathfinder/AetherPathfinder.lua', 'AetherLedger/AetherLedger_Trainers.lua'): L.execute(open(B + f).read(), f.split('/')[0])
L.execute(r'''for _,f in ipairs(frames) do if f.events.ADDON_LOADED and f.scripts.OnEvent then f.scripts.OnEvent(f,"ADDON_LOADED","AetherPathfinder"); f.scripts.OnEvent(f,"PLAYER_LOGIN") end end
AetherPathfinderDB.filters.profall = true; AetherPathfinderDB.otherFaction = true; AetherPathfinder_API.SetAllTypes(true)
for _, k in ipairs({ "profall", "class", "prof", "mytrainer", "supplies" }) do AetherPathfinder_API.SetShown(k, true) end
function tick(dt) for _,f in ipairs(frames) do local u=f.scripts.OnUpdate; if u and rawget(f,"parent")==nil and f~=Minimap then u(f, dt or 0.02) end end end
function GLOWS() AetherPathfinder_API.Refresh(); tick(2); tick(2); local o = {}; SEEN = 0; STEADY = {}
  for _, p in ipairs(Minimap.kids) do if p.isAetherPin and p.shown then SEEN = SEEN + #p.members
    if p.newsGlow == "on" then assert(p.halo.shown and not p.haloAnim.playing); for _, it in ipairs(p.members) do STEADY[#STEADY+1] = it.npc.name end
    elseif p.newsGlow then assert(p.halo.shown and p.haloAnim.playing); for _, it in ipairs(p.members) do o[#o+1] = it.npc.name end
    else assert(not p.halo or (not p.halo.shown and not p.haloAnim.playing)) end end end
  table.sort(o); return table.concat(o, " ") end
function TIP(n) for _, p in ipairs(Minimap.kids) do if p.isAetherPin and p.shown and p.npc.name == n then TIPS = {}; AetherPathfinder_API._PinTooltip(p); return table.concat(TIPS, " / ") end end return "" end
''')
def steady(): L.eval('GLOWS()'); return " ".join(sorted(L.eval('STEADY').values()))
g = lambda: L.eval('GLOWS()'); x = L.execute; tip = lambda n: L.eval('TIP("%s")' % n)
x('AetherLedgerDB = { trainers = { cat = {}, npcs = {}, chars = { ["Tester-Forever"] = { ["class:HUNTER:Orc"] = { bl = 12, bk = 0, known = {}, hid = {}, blocked = {}, visit = true } } } } }; AetherLedger_Trainers.Changed()')      # been to his class trainer
expect("nothing new: nobody glows", g(), ""); expect("...with everyone on the minimap", L.eval('SEEN') >= 7, True)
x('RANK = 50'); expect("skill 50, level 12: any trainer of yours can teach Journeyman; not the other faction's, supplies, or a tailor", g(), "High Low")
expect("...its tooltip says why", "You can train Journeyman Leatherworking here" in tip("Low"), True)
x('LEVEL = 9'); expect("level 9: can't train it yet, no glow", g(), ""); x('LEVEL = 12')
x('ON.rankUps = false'); expect("rank reminders off: no glow", g(), ""); x('ON.rankUps = nil')
x('RANK, MAX, LEVEL = 130, 150, 22'); expect("Expert: only the Artisan teaches it", g(), "High")
x('RANK, MAX = 60, 150')
x('''local d = AetherLedgerDB.trainers; d.cat.leatherworking = { ["Boots"] = { l = 0, k = 65, c = 1, by = { Low = true } }, ["Belt"] = { l = 0, k = 70, c = 1, by = { Low = true } } }
AetherLedger_Trainers.Changed()'''); expect("recipes not open yet", g(), "")
x('RANK = 70; AetherLedger_Trainers.Changed()'); expect("two recipes open: their trainer, and one you haven't visited", g(), "High Low")
expect("...how many", "2 Leatherworking recipes to learn" in tip("Low"), True)
x('AetherLedgerDB.trainers.npcs.High = { map = 100, x = .5, y = .5 }; AetherLedger_Trainers.Changed()'); expect("visited, and doesn't teach them: stops glowing", g(), "Low")
x('for _, m in pairs(AetherLedgerDB.trainers.chars) do m.leatherworking.known.Boots = true; m.leatherworking.known.Belt = true end; AetherLedger_Trainers.Changed()'); expect("trained: it stops", g(), "")
x('''AetherLedgerDB.trainers.cat["class:HUNTER:Orc"] = { ["Aspect|Rank 2"] = { l = 24, k = 0, c = 1, by = { Rexx = true } } }; AetherLedger_Trainers.Changed(); GLOWS(); LEVEL = 24; AetherLedger_Trainers.Changed()''')
expect("a new spell: your class trainer only", g(), "Rexx"); expect("...one is one", "1 spell to learn" in tip("Rexx"), True)
x('AetherPathfinderDB.trainerGlow = false'); expect("switched off in the Hub", g(), ""); x('AetherPathfinderDB.trainerGlow = true'); expect("...and back on", g(), "Rexx")
x('local i = AetherPathfinder_API.MakeIcon(Minimap, { name = "Rexx", sub = "Hunter Trainer", forClass = "HUNTER", cats = { classtrainer = true } }); i.isAetherPin = nil; ICONGLOW = i.newsGlow or false'); expect("the Find window's icons don't glow", L.eval('ICONGLOW'), False)
x('T0 = AetherLedger_Trainers; AetherLedger_Trainers = nil'); expect("without the Ledger: no glow, no error", g(), ""); x('AetherLedger_Trainers = T0; GLOWS()')
# Toast in the Undercity, Dec 28 14:23 (his saved lists): Cooking 106, never learned Crab Cake or Dry Pork Ribs, and nobody
# on the account had opened a first aid trainer's window.
x("""AetherPathfinder_Seed[101] = nil; AetherLedgerDB = { trainers = { cat = { cooking = { ["Crab Cake"] = { l = 0, k = 75, c = 200, by = { Eunice = true } }, ["Dry Pork Ribs"] = { l = 0, k = 80, c = 150, by = { Eunice = true } },
  ["Goblin Deviled Clams"] = { l = 0, k = 125, c = 300, by = { Eunice = true } }, ["Spider Sausage"] = { l = 0, k = 200, c = 4000, by = { Eunice = true } } } }, npcs = { Eunice = { map = 100, x = .5, y = .5, side = "H" } } } }
KNOWN = {}; for _, n in ipairs({ "Linen Bandage", "Heavy Linen Bandage", "Minor Healing Potion", "First Aid Kit", "Charred Wolf Meat", "Roasted Boar Meat", "Spiced Wolf Meat", "Boiled Clams", "Coyote Steak" }) do KNOWN[n] = true end
AetherItemIDDB = { known = { ["Tester-Forever"] = KNOWN } }
AID = 80; LEVEL = 15; AetherHub_Profile.Get = function() return { professions = { { key = "cooking", name = "Cooking", kind = "second", rank = 106, max = 150 }, { key = "firstaid", name = "First Aid", kind = "second", rank = AID, max = 150 } } } end
AetherLedger_Trainers.Changed()
SAY = function(name, sub) return table.concat(AetherLedger_Trainers.ForNPC({ name = name, sub = sub, cats = { prof = true } }) or {}, " / ") end""")
say = lambda n, s: L.eval('SAY("%s", "%s")' % (n, s))
expect("Toast: the cooking trainer has two he never learned", say("Eunice", "Cooking Trainer"), "2 Cooking recipes to learn")
expect("...first aid 80, no trainer ever visited: Lesser Healing Potion, Anti-Venom, Wool Bandage", say("Mary", "First Aid Trainer"), "3 First Aid recipes to learn")
x('AID = 50'); expect("...first aid 50: he knows it all", say("Mary", "First Aid Trainer"), ""); x('AID = 80')
expect("...but the tracker's lines stay quiet: nothing just opened", L.eval('#AetherLedger_Trainers.Due()'), 0)
x('KNOWN["Crab Cake"] = true; KNOWN["Dry Pork Ribs"] = true'); expect("learned both: it stops", say("Eunice", "Cooking Trainer"), "")
x('AetherItemIDDB = nil'); expect("no list of his recipes: it doesn't guess", say("Mary", "First Aid Trainer"), "")
x('AetherItemIDDB = { known = { ["Tester-Forever"] = { ["Copper Bar"] = true } } }'); expect("...nor from another profession's list", say("Mary", "First Aid Trainer"), "")
# Soup's mining (his saved lists): the trainer says "Tin Bar", his own list says "Smelt Tin"
x("""AetherItemIDDB = { known = { ["Tester-Forever"] = { ["Smelt Copper"] = true, ["Smelt Tin"] = true } } }
AetherLedgerDB.trainers.cat.mining = { ["Tin Bar"] = { l = 0, k = 65, c = 50, by = { Brom = true } }, ["Bronze Bar"] = { l = 0, k = 65, c = 200, by = { Brom = true } } }
AetherHub_Profile.Get = function() return { professions = { { key = "mining", name = "Mining", kind = "gather", rank = 71, max = 150 } } } end; AetherLedger_Trainers.Changed()""")
expect("mining: a bar you can already smelt doesn't count", say("Brom", "Mining Trainer"), "1 Mining recipe to learn")
# Mousse in Orgrimmar, Dec 29 07:24: a level 8 shaman, and nobody on the account had opened a shaman trainer's window
x("""AetherLedgerDB = { trainers = {} }; AetherItemIDDB = nil; AetherHub_Profile.Get = function() return { professions = {} } end; AetherPathfinder_API.ForgetKnown(); LEVEL = 3; AetherLedger_Trainers.Changed()""")
expect("level 3: no glow yet", g(), ""); x('LEVEL = 8; AetherLedger_Trainers.Changed()'); expect("level 8, never been to a class trainer: yours glows, no one else's", g(), "Rexx")
expect("...and says why", "You haven't been to your trainer yet: see what's new" in tip("Rexx"), True); expect("...the tracker stays quiet", L.eval('#AetherLedger_Trainers.Due()'), 0)
x('ON.newSpells = false; AetherLedger_Trainers.Changed()'); expect("spell reminders off: no glow", g(), ""); x('ON.newSpells = nil; AetherLedger_Trainers.Changed()')
x("""C_Trainer = { GetTrainerType = function() return 0 end }; LIST = {}; GetNumTrainerServices = function() return #LIST end; GetTrainerServiceInfo = function(i) local v = LIST[i]; return v[1], v[2], nil, v[3], v[4] end
GetTrainerServiceSkillReq = function() end; UN0 = UnitName; UnitName = function(u) if u == "npc" then return "Rexx" end return UN0(u) end
OPEN = function() for _, f in ipairs(frames) do if f.events.TRAINER_SHOW and f.events.TRAINER_UPDATE and f.events.TRAINER_CLOSED then EVF = f; f.scripts.OnEvent(f, "TRAINER_SHOW") end end AetherLedger_Trainers.Scan() end""")
x('OPEN()'); expect("visited, and the list was empty: it stops", g(), "")
x('for _, c in pairs(AetherLedgerDB.trainers.chars) do for _, m in pairs(c) do m.visit = nil end end; LIST = { { "Bolt", "available", 6, "Rank 2" }, { "Shock", "unavailable", 10, "Rank 1" } }; AetherLedger_Trainers.Changed(); OPEN()')
expect("visited, one spell there to learn: it glows for that", (g(), "1 spell to learn" in tip("Rexx")), ("Rexx", True))
x('LIST = { { "Shock", "unavailable", 10, "Rank 1" } }; AetherLedger_Trainers.Scan()'); expect("trained: it stops", g(), "")
x('LEVEL = 10; AetherLedger_Trainers.Changed()'); expect("level 10: the next one", (g(), "1 spell to learn" in tip("Rexx")), ("Rexx", True))
expect("a glowing icon sits over its neighbors, its haze under them", L.eval('(function() for _, p in ipairs(Minimap.kids) do if p.isAetherPin and p.shown and p.newsGlow then return p.haloFrame ~= nil and p.halo ~= nil end end end)()'), True)
# Mousse's real list: only Available was ticked, so it ends at 8, all bought
x("""AetherLedgerDB = { trainers = { cat = { ["class:HUNTER:Orc"] = { ["Shock|Rank 2"] = { l = 8, k = 0, c = 100, by = { Rexx = true } } } }, npcs = { Rexx = { map = 100, x = .5, y = .55 } }, chars = { ["Tester-Forever"] = { ["class:HUNTER:Orc"] = { bl = 1, bk = 0, known = { ["Shock|Rank 2"] = true }, hid = {}, blocked = {} } } } } }; LEVEL = 8; AetherLedger_Trainers.Changed()""")
expect("bought everything at 8: no glow", g(), ""); x('LEVEL = 9; AetherLedger_Trainers.Changed()'); expect("9: still none", g(), "")
x('LEVEL = 10; AetherLedger_Trainers.Changed()'); expect("10: his list stops at 8, so go and look", (g(), "Probably new spells" in tip("Rexx")), ("Rexx", True))
x('LIST = {}; OPEN(); AetherLedger_Trainers.Changed()'); expect("...went, nothing there: it stops", g(), "")
x('UnitName = UN0')
# Every class and profession trainer of yours glows, always (Dec 29 07:55); the ones with something new breathe
x('LEVEL = 3; AetherLedgerDB = { trainers = {} }; AetherItemIDDB = nil; KEY = "leatherworking"; AetherHub_Profile.Get = function() return { professions = { { key = KEY, name = PNAME, kind = "craft", rank = 10, max = 75 } } } end; AetherPathfinder_API.ForgetKnown(); AetherLedger_Trainers.Changed()')
expect("nothing to learn: none breathes", g(), ""); expect("...your class and profession trainers glow; not another class's, profession's, or faction's, nor supplies", steady(), "High Low Rexx")
x('RANK, MAX, LEVEL = 50, 75, 12; AetherHub_Profile.Get = function() return { professions = { { key = KEY, name = PNAME, kind = "craft", rank = RANK, max = MAX } } } end; for _, c in pairs(AetherLedgerDB.trainers.chars or {}) do for _, m in pairs(c) do m.visit = 12 end end; AetherLedger_Trainers.Changed()')
expect("one with something new breathes, the others stay lit", (g(), steady()), ("High Low", "Rexx"))
x('AetherPathfinderDB.trainerGlow = false'); expect("switched off in the Hub: none", (g(), steady()), ("", "")); x('AetherPathfinderDB.trainerGlow = true')
x('T0 = AetherLedger_Trainers; AetherLedger_Trainers = nil'); expect("without the Ledger: they still glow", steady(), "High Low Rexx"); x('AetherLedger_Trainers = T0; GLOWS()')
# The class trainer in the class color over a navy edge, professions blue (Dec 31 09:05, "love B")
x("""LOOK = function(n) GLOWS(); for _, p in ipairs(Minimap.kids) do if p.isAetherPin and p.shown and p.newsGlow then for _, it in ipairs(p.members) do if it.npc.name == n then
  local c = p.haloTint; return (c and string.format("%.2f %.2f %.2f", c[1], c[2], c[3]) or "blue") .. (p.haloEdge and p.haloEdge.shown and " edge" or "") .. string.format(" %.2f", p.haloA) end end end end return "none" end""")
x('GLOWS()'); look = lambda n: L.eval('LOOK("%s")' % n)
expect("class trainer: the class color, with its edge", look("Rexx").rsplit(" ", 1)[0], "0.67 0.83 0.45 edge"); expect("profession trainers: blue, no edge", [look(n).rsplit(" ", 1)[0] for n in ("Low", "High")], ["blue", "blue"])
expect("...neither stronger than picked", 0 < float(look("Rexx").split()[-1]) <= .8 and 0 < float(look("Low").split()[-1]) <= .6, True)
x('AetherPathfinderDB.trainerGlow = false; GLOWS(); EDGES = 0; for _, p in ipairs(Minimap.kids) do if p.isAetherPin and p.haloEdge and p.haloEdge.shown then EDGES = EDGES + 1 end end'); expect("switched off: no edge left behind", L.eval('EDGES'), 0)
x('AetherPathfinderDB.trainerGlow = true; GLOWS()'); expect("...and back", look("Rexx").rsplit(" ", 1)[0], "0.67 0.83 0.45 edge")
def cost(n=3000): t = time.perf_counter(); x('for _ = 1, %d do tick(0.034) end' % n); return (time.perf_counter() - t) / n * 1e3
a = cost(); x('AetherPathfinderDB.trainerGlow = false; GLOWS()'); b = cost(); print("     minimap pass: %.3f ms with the glow, %.3f without" % (a, b)); expect("the glow costs next to nothing", a - b < 0.1, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
