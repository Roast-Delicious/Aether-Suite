# AetherCoords 1.3.19 (user, Nov 29 15:32, option A): the waypoint note box
# gets "Add + Directions" when AetherLedger is there: it adds the waypoint
# and starts Ledger's directions to it. Without Ledger the box is as before.
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(open('coords_test.py').read())
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval
L.execute('function AskForNote() local sc = WorldMapFrame.ScrollContainer; NOW = NOW + 5; sc.scripts.OnMouseUp(sc, "LeftButton"); NOW = NOW + 0.2; sc.scripts.OnMouseUp(sc, "LeftButton") end')
L.execute('AetherLedger_Travel = nil; AskForNote(100, 0.3, 0.4)')
check(E('AetherCoordsNoteBox.shown and not AetherCoordsNoteBox.go.shown'), "no AetherLedger: no directions button")
check(E('AetherCoordsNoteBox.add.w') == 100, "no AetherLedger: Add and Cancel as before")
L.execute(r'''
STARTED = nil
AetherLedger_Travel = { Start = function(d) STARTED = d end }
AskForNote(100, 0.3, 0.4)
local b = AetherCoordsNoteBox.box; function b:GetText() return "Herb spot" end
N0 = #(AetherCoordsDB.waypoints or {})
''')
check(E('AetherCoordsNoteBox.go.shown'), "with AetherLedger: Add + Directions shows")
L.execute('AetherCoordsNoteBox.go.scripts.OnClick(AetherCoordsNoteBox.go); Tick()')
check(E('#AetherCoordsDB.waypoints') == E('N0') + 1, "the waypoint is added")
check(E('(function() local w = AetherCoordsDB.waypoints[#AetherCoordsDB.waypoints]; return STARTED ~= nil and STARTED.map == w.map and STARTED.x == w.x and STARTED.y == w.y end)()'), "directions start to the new waypoint's spot")
check(E('STARTED.name') == "Herb spot", "directions named after the note")
check(not E('AetherCoordsNoteBox.shown'), "the box closes")
L.execute('STARTED = nil; AskForNote(100, 0.6, 0.6); local b = AetherCoordsNoteBox.box; function b:GetText() return "" end; AetherCoordsNoteBox.go.scripts.OnClick(AetherCoordsNoteBox.go)')
check(E('STARTED.name') == "your waypoint", "no note: called \"your waypoint\"")
L.execute('STARTED = nil; AskForNote(100, 0.7, 0.7); AetherCoordsNoteBox.add.scripts.OnClick(AetherCoordsNoteBox.add)')
check(E('STARTED') is None, "plain Add: no directions")
w = E('AetherCoordsNoteBox.w')
check(12 + 128 + 6 + 70 + 6 + 70 + 12 <= w, "three buttons fit the box (%s wide)" % w)
# click a star on the map: directions there (user Dec 16 06:28)
L.execute("STARTED = nil; Tick(); STAR = nil; for _,p in ipairs(WorldMapFrame.ScrollContainer.Child.kids) do if rawget(p,'isAetherPin') and rawget(p,'wp') and p.shown and p.wp.note == 'Herb spot' then STAR = p end end")
check(E('STAR ~= nil'), "the waypoint's star is on the map")
L.execute('LINES = {}; STAR.scripts.OnEnter(STAR)')
check("Click: directions here" in E('table.concat(LINES, "|")'), "its tooltip says a click gives directions")
L.execute('STAR.scripts.OnClick(STAR, "LeftButton")')
check(E('STARTED ~= nil and STARTED.name == "Herb spot" and STARTED.map == STAR.wp.map and STARTED.x == STAR.wp.x'), "left-click: directions to it")
L.execute('GONE = false; AetherLedger_Travel.WaypointRemoved = function(w) GONE = w end; W0 = STAR.wp')
L.execute('N1 = #AetherCoordsDB.waypoints; STARTED = nil; STAR.scripts.OnClick(STAR, "RightButton")')
check(E('#AetherCoordsDB.waypoints') == E('N1') - 1 and E('STARTED') is None, "right-click still removes it")
# Dec 18 06:33: taking a waypoint off yourself tells AetherLedger (its directions end if they lead there)
check(E('GONE == W0'), "right-click: AetherLedger told which waypoint went")
L.execute('GONE = false; SlashCmdList.AETHERWAY("50 50 x"); SlashCmdList.AETHERWAY("remove " .. #AetherCoordsDB.waypoints)')
check(E('GONE ~= false and GONE ~= nil'), "/way remove: AetherLedger told")
L.execute('PLACED = nil; AetherLedger_Travel.WaypointPlaced = function(w) PLACED = w end; SlashCmdList.AETHERWAY("40 40 herbs")')
check(E('PLACED ~= nil and PLACED.note == "herbs"'), "/way 40 40: AetherLedger told a waypoint was placed")
L.execute('PLACED = nil; AskForNote(100, 0.2, 0.2); local b = AetherCoordsNoteBox.box; function b:GetText() return "ore" end; AetherCoordsNoteBox.add.scripts.OnClick(AetherCoordsNoteBox.add)')
check(E('PLACED ~= nil and PLACED.note == "ore"'), "map note box Add: AetherLedger told")
L.execute('GONE = false; SlashCmdList.AETHERWAY("clear")')
check(E('GONE') is None, "/way clear: AetherLedger told (all)")
print("ALL OK" if ok else "SOME FAILED")
