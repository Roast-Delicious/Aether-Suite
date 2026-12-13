# Sticky suggestions and Ledger's waypoints (AetherLedger 1.18.0, Dec 4
# 14:58): no suggestion pops up while you follow directions (held until they
# end); Ledger's waypoints are marked and swept, so they don't pile up (a
# /reload used to break the link to the old one); yours are never touched.
src = open('hub_route_test.py').read()
exec(src.split("L.execute('AetherHub_Toggle(\"Quests\")')")[0])
L.execute(r'''
WPS = {}
AetherCoords_API = {
  AddWaypoint = function(m, x, y, note, npc)
    for _, w in ipairs(WPS) do if w.map == m and math.abs(w.x - x) < 0.002 and math.abs(w.y - y) < 0.002 then return w, false end end
    local w = { map = m, x = x, y = y, note = note, npc = npc }; WPS[#WPS + 1] = w; return w, true end,
  RemoveWaypoint = function(wp) for i, w in ipairs(WPS) do if w == wp then table.remove(WPS, i) return end end end,
  Remove = function(wp) for i, w in ipairs(WPS) do if w == wp then table.remove(WPS, i) return end end end,
  RemoveOwned = function(owner) for i = #WPS, 1, -1 do if WPS[i].owner == owner then table.remove(WPS, i) end end end,
  List = function() local t = {} for i, w in ipairs(WPS) do t[i] = w end return t end,
  SetRoute = function(l) ROUTE = l end,
}
function NOTES() local t = {} for _, w in ipairs(WPS) do t[#t + 1] = w.note end table.sort(t) return table.concat(t, " | ") end
function OURS() local n = 0 for _, w in ipairs(WPS) do if w.owner == "AetherLedger" then n = n + 1 end end return n end
''')
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))

# --- waypoints
# Stand a little off Gus's giver: a star placed right where you stand is
# cleared on arrival (Ledger 1.24.4 picks the hub's first giver by id).
L.execute('PLAYER = { map = 101, x = 0.47, y = 0.5 }')
L.execute('WPS = { { map = 101, x = 0.3, y = 0.3, note = "mine" } }; AetherLedger_API.PlanAgain(); AetherLedger_API.GoStop(2)')
expect("directions: one star of Ledger's (marked), yours kept", (L.eval('OURS()'), L.eval('NOTES()')), (1, "Quests: Ena | mine"))
# a /reload: Ledger's saved copy is no longer the same table as the star
L.execute('local w = AetherLedgerDB.waypoint; AetherLedgerDB.waypoint = { map = w.map, x = w.x, y = w.y, note = w.note }')
L.execute('AetherLedger_API.GoStop(1)')
expect("after a reload, new directions still replace the old star (no pile-up)", (L.eval('OURS()'), L.eval('NOTES()')), (1, "Quests: Gus | mine"))
L.execute('AetherLedger_Travel.Close()')
expect("closing the directions: Ledger's star goes, yours stays", L.eval('NOTES()'), "mine")
# directions to a spot where your own star already is: it's used, not taken over
L.execute('WPS = { { map = 101, x = 0.80, y = 0.50, note = "my star on Ena" } }; AetherLedger_API.GoStop(2); AetherLedger_Travel.Close()')
expect("your star on the same spot isn't removed with the directions", L.eval('NOTES()'), "my star on Ena")
# login: old stars from earlier versions (by label / NPC), once; marked ones every time
L.execute('''WPS = { { map = 101, x = 0.1, y = 0.1, note = "Quests: Old Hub", npc = "Gus" }, { map = 101, x = 0.2, y = 0.2, note = "Turn in: Old Quest" },
  { map = 101, x = 0.25, y = 0.25, note = "Exit to Loch Modan" }, { map = 101, x = 0.3, y = 0.3, note = "Rok'Alim" },
  { map = 101, x = 0.4, y = 0.4, note = "Flight master: Ann", owner = "AetherLedger" } }''')
expect("login sweep: Ledger's old stars go, yours ('Rok'Alim') stays", (L.eval('AetherLedger_SweepAtLogin()'), L.eval('NOTES()')), (4, "Rok'Alim"))
expect("...and chat says how many", any('cleared 4 old waypoints' in str(L.eval('OUT[%d]' % i)) for i in range(1, L.eval('#OUT') + 1)), True)
L.execute('WPS[#WPS + 1] = { map = 101, x = 0.6, y = 0.6, note = "Quests: Something" }')
expect("...the label sweep runs once per character (your own 'Quests:' note later stays)", (L.eval('AetherLedger_SweepAtLogin()'), L.eval('#WPS')), (0, 2))

# --- sticky suggestions
L.execute('AetherLedger_API.GoStop(2)')
expect("following directions", L.eval('AetherLedger_Travel.DestMap()'), 101)
L.execute('AetherLedgerNotice = AetherLedgerNotice or nil; if AetherLedgerNotice then AetherLedgerNotice:Hide() end; AetherLedger_Suggest(false)')
expect("a zone check on the way: no suggestion, held", (L.eval('AetherLedger_SuggestHeld()'), L.eval('AetherLedgerNotice and AetherLedgerNotice.shown or false')), (True, False))
L.execute('TIMERS = {}; AetherLedger_Travel.Close()')
expect("directions end: the held suggestion is checked again", (L.eval('AetherLedger_SuggestHeld()'), L.eval('#TIMERS') >= 1), (False, True))
L.execute('AetherLedger_Suggest(true)')
expect("asking (Show Route Now) always works", L.eval('AetherLedger_SuggestHeld()'), False)
L.execute('AetherLedger_API.GoStop(2); AetherLedger_Suggest(true)')
expect("...even while following directions", L.eval('AetherLedger_SuggestHeld()'), False)
L.execute('AetherLedger_Travel.Close()')
print("PASS" if ok else "FAILED"); import sys; sys.exit(0 if ok else 1)
