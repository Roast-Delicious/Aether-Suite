# New recipes and spells at your trainer (AetherLedger_Trainers, Dec 28).
# Runs the real file against a trainer window that behaves like Forever's.
import lupa.lua51 as lupa, sys, os, time
L = lupa.LuaRuntime(unpack_returned_tuples=True); ok = True; x = L.execute; g = L.eval; B = '/home/claude/brand/'
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
x(r'''
OUT, FR, TIMERS, NOW = {}, {}, {}, 100
print = function(s) OUT[#OUT + 1] = s end; GetTime = function() return NOW end
C_Timer = { After = function(d, fn) TIMERS[#TIMERS + 1] = { NOW + d, fn } end }
function WAIT(s) NOW = NOW + s; for _ = 1, 9 do local t = TIMERS; TIMERS = {}; for _, v in ipairs(t) do if v[1] <= NOW then v[2]() else TIMERS[#TIMERS + 1] = v end end end end
local M = {}; M.__index = function(_, k) return M[k] or (type(k) == "string" and k:match("^[A-Z]") and function() end) or nil end
function NEW(p) local o = setmetatable({ parent = p, shown = true, s = {}, hooks = {} }, M); FR[#FR + 1] = o; return o end
CreateFrame = function(_, _, p) return NEW(p) end; M.CreateTexture = NEW; M.CreateFontString = NEW
M.SetText = function(s, t) s.text = t end; M.SetTexture = function(s, t) s.tex = t end; M.Show = function(s) s.shown = true end; M.Hide = function(s) s.shown = false end
M.SetShown = function(s, v) s.shown = v and true or false end; M.IsShown = function(s) return s.shown end; M.SetScript = function(s, k, f) s.s[k] = f end; M.HookScript = function(s, k, f) s.hooks[k] = f end
M.SetPoint = function(s, ...) s.pt = { ... } end; M.GetPoint = function(s) return unpack(s.pt) end; M.SetSize = function(s, w, h) s.w, s.h = w, h end; M.SetFont = function() return true end
for _, k in ipairs({ "Left", "Right", "Top", "Bottom" }) do M["Get" .. k] = function(s) return s[k] end end
UIParent = NEW(); TIPS = {}; GameTooltip = NEW(); GameTooltip.AddLine = function(_, t) TIPS[#TIPS + 1] = t end; GameTooltip.AddDoubleLine = function(_, a, b) TIPS[#TIPS + 1] = a .. " = " .. b end
LEVEL, RANK, NAME, RACE, INST = 12, 45, "Soup", "Scourge", false
UnitName = function(u) if u == "npc" then return NPC end return NAME end; UnitLevel = function() return LEVEL end; GetRealmName = function() return "R" end
UnitClass = function() return "Warlock", "WARLOCK", 9 end; UnitRace = function() return "Undead", RACE, 5 end; UnitFactionGroup = function() return "Horde" end; IsInInstance = function() return INST end
PROFS = { { key = "tailoring", name = "Tailoring", words = { "tailor" }, kind = "craft" }, { key = "mining", name = "Mining", words = { "mining" }, kind = "gather" } }
ON = {}; AetherHub_Profile = { PROFESSIONS = PROFS, Get = function() return { professions = RANK and { { key = "tailoring", name = "Tailoring", rank = RANK, max = 75 } } or {} } end, Interest = function(k) return ON[k] ~= false end }
MAPS = { [1458] = { "Undercity", 0, 0 }, [1420] = { "Tirisfal Glades", 100, 0 }, [1454] = { "Orgrimmar", 9000, 0 } }; MAP = 1420
CreateVector2D = function(a, b) return { x = a, y = b } end
C_Map = { GetBestMapForUnit = function() return MAP end, GetPlayerMapPosition = function() return { GetXY = function() return .5, .5 end } end, GetMapInfo = function(m) return { name = MAPS[m][1], parentMapID = 1 } end,
  GetWorldPosFromMapPos = function(m, v) return m == 1454 and 1 or 0, { x = MAPS[m][2] + v.x, y = v.y } end }
AetherPathfinder_API = { Trainers = function(w, t) ASKED = { w[1], t and t[1] }; return { { name = "Orgrimmar Tailor", map = 1454, x = .5, y = .5 }, { name = "Rhiannon Davis", map = 1458, x = .7, y = .3 } } end }
AetherLedger_GoToSpot = function(...) WENT = { ... } end
C_Trainer = { GetTrainerType = function() return KIND end }; C_TooltipInfo = { GetUnit = function() return { lines = { {}, { leftText = TITLE } } } end }
SHOW = { available = true, unavailable = true, used = false }; SETS = 0; SetTrainerServiceTypeFilter = function() SETS = SETS + 1 end; GetTrainerServiceTypeFilter = function(k) return SHOW[k] end
-- LIST: name, rank text, level, skill, cost, ability, own (bought)
function State(e) if e.own then return "used" end; if e[3] <= LEVEL and e[4] <= (RANK or 0) and (not e[6] or HAS and HAS[e[6]]) then return "available" end; return "unavailable" end
function V() local v = {}; for _, e in ipairs(LIST) do if SHOW[State(e)] then v[#v + 1] = e end end; return v end
GetNumTrainerServices = function() return #V() end; GetTrainerServiceStepIndex = function() end
GetTrainerServiceInfo = function(i) local e = V()[i]; if LOADING == e[1] then return nil end; return e[1], State(e), "t", e[3], e[2] or "" end
GetTrainerServiceSkillReq = function(i) local e = V()[i]; if KIND == 2 and e[4] > 0 then return SK or "Tailoring", e[4], true end end
GetTrainerServiceCost = function(i) return V()[i][5] end; GetTrainerServiceNumAbilityReq = function(i) return V()[i][6] and 1 or 0 end
GetTrainerServiceAbilityReq = function(i) local a = V()[i][6]; return a, HAS and HAS[a] or false end
TAILOR = { { "Journeyman Tailor", nil, 10, 50, 500 }, { "Brown Linen Shirt", nil, 0, 1, 50, own = true }, { "Linen Belt", nil, 0, 15, 50 }, { "Reinforced Linen Cape", nil, 0, 60, 200 }, { "Linen Britches", nil, 0, 70, 250 }, { "Linen Vest", nil, 0, 70, 300 }, { "Shadoweave Mask", nil, 0, 60, 900, "Shadoweave Tailoring" } }
WARLOCK = { { "Shadow Bolt", "Rank 2", 6, 0, 100, own = true }, { "Shadow Bolt", "Rank 3", 12, 0, 600 }, { "Shadow Bolt", "Rank 4", 20, 0, 1000, "Shadow Bolt (Rank 3)" }, { "Fear", "Rank 1", 14, 0, 900 } }
function VISIT(npc, kind, title, list) NPC, KIND, TITLE, LIST = npc, kind, title, list; EV("TRAINER_SHOW"); WAIT(1) end
function BUY(n, r) for _, e in ipairs(LIST) do if e[1] == n and e[2] == r then e.own = true end end; EV("TRAINER_UPDATE"); WAIT(1) end
function LEAVE() EV("TRAINER_CLOSED"); NPC = nil; WAIT(1) end
MOD = NEW(); MOD.Header = NEW(MOD); ANCHOR = NEW(MOD)
AetherLedger_TrackerRepaint = function() PAINTS = (PAINTS or 0) + 1; UNDER = AetherLedger_Trainers.PlaceFrom(MOD, ANCHOR) end
function SEE() local o = {}; for _, r in ipairs(FR) do if r.item and r.shown and r.parent.shown then o[#o + 1] = r.head.text .. " " .. r.sub.text end end; return table.concat(o, " / ") end
function ROWOF(t) for _, r in ipairs(FR) do if r.item and r.shown and r.head.text:find(t, 1, true) then return r end end end
function UP(n) RANK = n; EV("SKILL_LINES_CHANGED"); WAIT(2) end
''')
src = open(B + 'AetherLedger/AetherLedger_Trainers.lua').read()
def load(): x('for i = 1, #FR do FR[i] = nil end'); x(src); x('for _, o in ipairs(FR) do if o.s.OnEvent then EVF = o end end; EV = function(...) EVF.s.OnEvent(EVF, ...) end; EV("PLAYER_LOGIN"); WAIT(7)')
load(); see = lambda: g('SEE()')
expect("no trainer seen yet: nothing, and the checklist keeps its place", (see(), g('UNDER == ANCHOR')), ("", True))
x('VISIT("Josef Gregorian", 2, "Tailoring Trainer", TAILOR)')
expect("first visit: what you could already learn isn't news", see(), "")
c = g('AetherLedgerDB.trainers.cat.tailoring'); expect("...the whole list is saved, the rank itself left out", sorted(c.keys()), ['Linen Belt', 'Linen Britches', 'Linen Vest', 'Reinforced Linen Cape', 'Shadoweave Mask'])
expect("...and the window's filter was never touched", g('SETS'), 0)
x('LEAVE(); UP(59)'); expect("tailoring 59: quiet", see(), "")
x('UP(60)'); expect("60: one recipe, the trainer who teaches it (a specialty you don't have isn't counted)", see(), "Tailoring: 1 new recipe - at Josef Gregorian, Tirisfal Glades")
x('UP(70)'); expect("70: three", see(), "Tailoring: 3 new recipes - at Josef Gregorian, Tirisfal Glades")
n = g('PAINTS'); x('UP(71); UP(72)'); expect("skill-ups that open nothing don't redraw the tracker", g('PAINTS'), n)
x('local r = ROWOF("Tailoring"); r.s.OnEnter(r); WAIT(.5)'); a = g('#TIPS'); x('WAIT(.5)')
expect("pointing at it: after a moment, the list with prices", (a, list(g('TIPS').values())), (0, ["New at your trainer", "Reinforced Linen Cape = 2s", "Linen Britches = 2s 50c", "Linen Vest = 3s", "Click: directions to Josef Gregorian", "Right-click: hide until the next ones"]))
x('local r = ROWOF("Tailoring"); r.s.OnClick(r, "LeftButton")'); expect("click: directions", (g('WENT[1]'), g('WENT[2]')), ("Josef Gregorian", 1420))
x('INST = true; AetherLedger_TrackerRepaint()'); expect("in a dungeon: hidden", see(), ""); x('INST = false; AetherLedger_TrackerRepaint()')
x('VISIT("Josef Gregorian", 2, "Tailoring Trainer", TAILOR); BUY("Linen Vest")'); expect("bought one (it drops off the list): two left", see(), "Tailoring: 2 new recipes - at Josef Gregorian, Tirisfal Glades")
x('SHOW.used = true; BUY("Linen Britches"); SHOW.used = false; LEAVE()'); expect("bought one with Already Known shown: one left", see().split(' - ')[0], "Tailoring: 1 new recipe")
x('local r = ROWOF("Tailoring"); r.s.OnClick(r, "RightButton")'); expect("right-click: hidden", see(), "")
expect("shown again from the Hub", (g('AetherLedger_Trainers.Unhide()'), see().split(' - ')[0]), (1, "Tailoring: 1 new recipe"))
x('ON.newRecipes = false; AetherLedger_Trainers.Changed()'); expect("switched off: nothing", see(), ""); x('ON.newRecipes = nil; AetherLedger_Trainers.Changed()')
# a class quest not picked up (Dec 29): its line comes first
x('QS = { { id = 1516, name = "Call of Earth", level = 4, giver = "Canaga Earthcaller", map = 1454, x = .4, y = .7 } }; AetherLedger_API = { ClassQuests = function() return QS end, GoQuest = function(i) WENTQ = i end, StopQuest = function(i) STOPPED = i; QS = {} end }; AetherLedger_TrackerRepaint()')
expect("a class quest and a recipe: both, the quest first", see(), "Warlock quest: Call of Earth - at Canaga Earthcaller, Orgrimmar / Tailoring: 1 new recipe - at Josef Gregorian, Tirisfal Glades")
x('TIPS = {}; local r = ROWOF("Call of Earth"); r.s.OnEnter(r); WAIT(1)'); expect("...pointing at it", list(g('TIPS').values())[:2], ["A class quest you haven't picked up yet", "[4] Call of Earth"])
x('local r = ROWOF("Call of Earth"); r.s.OnClick(r, "LeftButton")'); expect("...click: directions", g('WENTQ'), 1516)
x('local r = ROWOF("Call of Earth"); r.s.OnClick(r, "RightButton"); AetherLedger_TrackerRepaint()'); expect("...right-click: gone, the recipe stays", (g('STOPPED'), see().split(' - ')[0]), (1516, "Tailoring: 1 new recipe"))
x('AetherLedger_API = nil; TIPS = {}')
# class
x('VISIT("Maximillion", 0, "Warlock Trainer", WARLOCK); BUY("Shadow Bolt", "Rank 3"); LEAVE(); LEVEL = 13; EV("PLAYER_LEVEL_UP", 14)')
expect("level 14 (the game still says 13): a new spell", "Warlock: 1 new spell - at Maximillion" in see(), True)
x('EV("PLAYER_LEVEL_UP", 20)'); expect("20: two, a rank that needs the one before included", "Warlock: 2 new spells" in see(), True)
for npc, title in (("Zachariah", "Riding Trainer"), ("Archibald", "Weapon Master"), ("Lexington", "Portal Trainer")): x('VISIT("%s", 0, "%s", { { "Thing", nil, 1, 0, 5 } }); LEAVE()' % (npc, title))
expect("riding, weapon, and portal trainers aren't kept", sorted(g('AetherLedgerDB.trainers.cat').keys()), ['class:WARLOCK:Scourge', 'tailoring'])
# nearest
x('MAP = 1454; EV("ZONE_CHANGED_NEW_AREA")'); expect("in Orgrimmar: the trainer there", "Orgrimmar Tailor, Orgrimmar" in see(), True); x('MAP = 1420; EV("ZONE_CHANGED_NEW_AREA")')
# the shortest trip, not the closest on the map (user, Jan 2: Hillsbrad, sent to the Swamp of Sorrows)
x("""MAPS[1424] = { "Hillsbrad", 300, 0 }; TRIPS, SECS = 0, { [1420] = 900, [1458] = 1200, [1454] = 400 }; RISK = {}
AetherLedger_Travel = { Flights = function() return {} end, Beats = function(t, k, bt, bk, r) if not bt then return true end return k < bk or (k == bk and t < bt * r) end,
  Trip = function(_, to) TRIPS = TRIPS + 1; return SECS[to.map], "", RISK[to.map] or 0 end }
MAP = 1424; EV("ZONE_CHANGED_NEW_AREA"); FIRST = SEE(); WAIT(0)""")
expect("the closest until the trips are in, then the shortest trip", ("Josef Gregorian" in g('FIRST'), "Orgrimmar Tailor, Orgrimmar" in see()), (True, True))
n = g('TRIPS'); x('WAIT(25); AetherLedger_TrackerRepaint(); WAIT(1)'); expect("one trip per map for each of the two lines, and none again while you stand still", (n, g('TRIPS')), (6, 6))
x('RISK[1454] = 1e6; MAPS[1424][2] = 900; WAIT(25); AetherLedger_TrackerRepaint(); S1 = SEE(); WAIT(1)'); expect("moved on: worked out again, the old answer up meanwhile; the safe way wins over a shorter dangerous one", ("Orgrimmar Tailor" in g('S1'), "Josef Gregorian" in see()), (True, True))
x('FIGHT = true; InCombatLockdown = function() return FIGHT end; TRIPS = 0; RISK = {}; MAPS[1424][2] = 2000; WAIT(25); AetherLedger_TrackerRepaint(); WAIT(1)'); a = g('TRIPS'); x('FIGHT = false; WAIT(25); AetherLedger_TrackerRepaint(); WAIT(1)'); expect("never in a fight, but after it", (a, g('TRIPS'), "Orgrimmar Tailor" in see()), (0, 6, True))
x('TRIPS = 0; MAP = 1420; EV("ZONE_CHANGED_NEW_AREA"); WAIT(1)'); expect("a trainer on the map you're on: no trips", (g('TRIPS'), "Josef Gregorian" in see()), (0, True)); x('AetherLedger_Travel = nil')
# loading names, filters
x('LOADING = "Linen Belt"; TAILOR[#TAILOR + 1] = { "Red Vest", nil, 0, 72, 400 }; VISIT("Josef Gregorian", 2, "", TAILOR)'); expect("a name still loading: nothing is taken for learned", g('AetherLedgerDB.trainers.chars["Soup-R"].tailoring.known["Linen Belt"]'), None)
x('LOADING = nil; EV("TRAINER_SERVICE_INFO_NAME_UPDATE"); WAIT(1); LEAVE()'); expect("...it's in: the new one counts", "Tailoring: 2 new recipes" in see(), True)
x('SHOW.unavailable = false; OUT = {}; VISIT("Josef Gregorian", 2, "", TAILOR); VISIT("Josef Gregorian", 2, "", TAILOR); LEAVE(); SHOW.unavailable = true'); expect("Unavailable filtered out: says so once, forgets nothing", (g('#OUT'), "Tailoring: 2 new recipes" in see()), (1, True))
# only Available ticked, and you buy the last one: the list is empty, and you know it
x('SHOW.unavailable = false; SOLO = { { "Last Hat", nil, 0, 71, 9 } }; VISIT("Josef Gregorian", 2, "", SOLO); BUY("Last Hat"); LEAVE(); SHOW.unavailable = true'); expect("bought the only recipe shown: known", g('AetherLedgerDB.trainers.chars["Soup-R"].tailoring.known["Last Hat"]'), True)
x('SHOW.unavailable = false; SOLO = { { "Next Hat", nil, 0, 71, 9 } }; VISIT("Josef Gregorian", 2, "", SOLO); SHOW.available = false; EV("TRAINER_UPDATE"); WAIT(1); LEAVE(); SHOW.available, SHOW.unavailable = true, true'); expect("...but unticking Available isn't buying", g('AetherLedgerDB.trainers.chars["Soup-R"].tailoring.known["Next Hat"]'), None)
x('AetherLedgerDB.trainers.cat.tailoring["Next Hat"] = nil; AetherLedgerDB.trainers.cat.tailoring["Last Hat"] = nil; AetherLedger_Trainers.Changed()')
# an alt, a new login
x('NAME = "Toast"; RACE = "Troll"; LEVEL = 9; RANK = 64'); load(); expect("another tailor who never saw a trainer: only what opens from here on", see(), "")
x('UP(70)'); expect("...at 70, from what Soup's trainer taught us", see().split(' - ')[0], "Tailoring: 2 new recipes")
x('RANK = nil; EV("SKILL_LINES_CHANGED"); WAIT(2)'); expect("dropped the profession: gone", see(), "")
x('VISIT("Josef Gregorian", 2, "", TAILOR); LEAVE()'); expect("a trainer of a profession you don't have marks nothing learned", g('next(AetherLedgerDB.trainers.chars["Toast-R"].tailoring.known)'), None)
# room for the directions window
x('NAME = "Soup"; RACE = "Scourge"; LEVEL = 20; RANK = 72'); load()
x('''M_ = getmetatable(UIParent); function UIParent:GetEffectiveScale() return 1 end
for _, o in ipairs({ MOD.Header, ANCHOR }) do o.IsVisible = function() return true end; o.GetEffectiveScale = function() return 1 end end
function PUT(o, l, r, t, b) o.Left, o.Right, o.Top, o.Bottom = l, r, t, b end
W = NEW(UIParent); W.K = 1; W.IsVisible = W.IsShown; W.GetEffectiveScale = function() return W.K end
W.pt = { "TOPLEFT", UIParent, "BOTTOMLEFT", 1193, 294 }; PUT(W, 1193, 1595, 294, 175)
AetherMeterFrame = NEW(UIParent); AetherMeterFrame.IsVisible = AetherMeterFrame.IsShown; AetherMeterFrame.GetEffectiveScale = function() return 1 end; PUT(AetherMeterFrame, 1364, 1696, 135, 0)
AetherLedgerTravel = W; ON.newRecipes, ON.newSpells = false, false; PUT(MOD.Header, 1365, 1615, 729, 710)
function LIST(b) PUT(ANCHOR, 1365, 1615, 250, b); AetherLedger_Trainers.Changed(); return math.floor(W.pt[4] + .5), math.floor(W.pt[5] + .5) end''')
expect("his 10:14 clip: nine quests over the directions, the meter below: the window goes beside the list", g('LIST(218)'), (927, 294))
expect("...a short list again: back in its own place", g('LIST(400)'), (1193, 294))
x('AetherMeterFrame.shown = false'); expect("no meter below: just under the list", g('LIST(218)'), (1193, 212)); expect("...a longer one, no room left: beside it", g('LIST(100)'), (927, 294)); x('AetherMeterFrame.shown = true')
x('LIST(400); IsMouseButtonDown = function() return DOWN end; DOWN = true'); a = g('LIST(218)'); x('DOWN = false; WAIT(1)'); expect("not while a mouse button is down, then it does", (a, g('W.pt[4]')), ((1193, 294), 927))
x('W.pt = { "TOPLEFT", UIParent, "BOTTOMLEFT", 300, 500 }; PUT(W, 300, 702, 500, 381)'); expect("dragged clear of the list: stays where you put it", g('LIST(218)'), (300, 500))
x('W.K = .8; W.pt = { "TOPLEFT", UIParent, "BOTTOMLEFT", 1193 / .8, 294 / .8 }; PUT(W, 1193 / .8, 1595 / .8, 294 / .8, 175 / .8)'); a = g('LIST(218)'); expect("sized with its corner: still ends beside the list", abs(a[0] * .8 + 402 - (1365 - 36 * .8)) < 1, True); x('W.K = 1; ON = {}; AetherLedger_Trainers.Changed()')
x('AetherLedger_Trainers.Test()'); expect("/ledger trainers test", see().split(' - ')[0], "Tailoring: 2 new recipes"); x('WAIT(31)'); expect("...ends by itself", "Your Trainer" in see(), False)
r = " | ".join(g('AetherLedger_Trainers.Report()').values()); print("     " + r); expect("/ledger trainers", "Reinforced Linen Cape" in r and "tailoring 7" in r and "WARLOCK (Scourge) 3" in r, True)
# speed: a 300-recipe list, tracker redraws and a full check
x('for i = 1, 300 do AetherLedgerDB.trainers.cat.tailoring["R" .. i] = { l = 0, k = i, c = 5, by = { X = true } } end')
t = time.perf_counter(); x('for i = 1, 200 do AetherLedger_Trainers.Changed() end'); a = (time.perf_counter() - t) * 5
t = time.perf_counter(); x('for i = 1, 5000 do AetherLedger_TrackerRepaint() end'); b = (time.perf_counter() - t) / 5
print("     %.2f ms for a full check of 300 recipes, %.3f ms a tracker redraw" % (a, b)); expect("cheap", a < 4 and b < .2, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
