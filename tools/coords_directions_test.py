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
print("ALL OK" if ok else "SOME FAILED")
