# Drag a Hub page to scroll it (user Dec 16 03:00-03:17: "can't drag to
# scroll in the hub"; the drag moved the window). Drag up -> the page moves
# up (scrolls down), clamped; a short page still moves the window; switching
# pages ends a drag.
src = open('hub_pages_test.py').read()
exec(src.split('ok = True')[0])
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
L.execute(r'''
CX, CY = 500, 500
GetCursorPosition = function() return CX, CY end
MOVES = 0
AetherHub_Toggle("Quests")
for _, o in ipairs(FR) do if rawget(o, "OnDragStart") and rawget(o, "content") then VIEW = o end end
VIEW.h = 300; VIEW.content.h = 1000; VIEW.content.y = -988; VIEW.content.notes = {}
HUBF = AetherHubFrame
HUBF.StartMoving = function() MOVES = MOVES + 1 end
HUBF.StopMovingOrSizing = function() end
''')
check(L.eval('VIEW ~= nil'), "the page's scroll view takes drags")
L.execute('VIEW.vs = 100; VIEW.OnDragStart(VIEW)')
check(L.eval('rawget(VIEW, "OnUpdate") ~= nil') and L.eval('MOVES') == 0, "dragging a long page scrolls it, the window stays put")
L.execute('CY = 560; VIEW.OnUpdate(VIEW, 0.016)')
check(L.eval('VIEW.vs') == 160, "drag up 60 -> scrolled down 60 (%s)" % L.eval('VIEW.vs'))
L.execute('CY = 300; VIEW.OnUpdate(VIEW, 0.016)')
check(L.eval('VIEW.vs') == 0, "dragging down stops at the top")
L.execute('CY = 2000; VIEW.OnUpdate(VIEW, 0.016)')
check(L.eval('VIEW.vs') == 700, "and up stops at the bottom (%s)" % L.eval('VIEW.vs'))
L.execute('VIEW.OnDragStop(VIEW)')
check(L.eval('rawget(VIEW, "OnUpdate") == nil'), "letting go ends the drag")
L.execute('VIEW.content.h = 200; VIEW.content.y = -188; VIEW.vs = 0; VIEW.OnDragStart(VIEW)')
check(L.eval('MOVES') == 1, "a page too short to scroll moves the window instead")
L.execute('VIEW.OnDragStop(VIEW)')
L.execute('VIEW.content.h = 1000; VIEW.content.y = -988; VIEW.OnDragStart(VIEW); VIEW.OnHide(VIEW)')
check(L.eval('rawget(VIEW, "OnUpdate") == nil'), "hiding the page (another page picked) ends a drag")
print("ALL OK" if ok else "FAILED")
