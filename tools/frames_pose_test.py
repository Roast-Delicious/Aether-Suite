# Portrait poses (user Dec 16 07:02, "Go ahead and create the command"):
# /af portraits pose [who] next|prev|<id>|off steps through the animations the
# model has; the pick is saved and played again whenever the model loads.
src = open('frames_portrait_test.py').read()
exec(src.split("ok = True")[0])
L.execute(r'''
OUT = {}; print = function(...) local t = {} for i = 1, select("#", ...) do t[#t + 1] = tostring(select(i, ...)) end OUT[#OUT + 1] = table.concat(t, " ") end
-- the pet's model: a bird with a few animations
HAS = { [0] = true, [4] = true, [5] = true, [71] = true, [72] = true, [74] = true }
local m = AetherFramesPet and AetherFramesPet.model
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval
P = 'AetherFramesPet'
L.execute(P + '.shown = true; ' + P + '.model.shown = true')
L.execute('local m = ' + P + '.model; m.HasAnimation = function(_, id) return HAS[id] == true end; m.SetAnimation = function(self, id) self.anim = id end')
def slash(t):
    L.execute('OUT = {}; SlashCmdList.AETHERFRAMES(%r)' % t)
    return E('OUT[#OUT]') or ""
out = slash("portraits pose next")
check(E(P + '.model.anim') == 4 and "animation 4 (Walk), 2 of 6" in out, "next: the model's next animation, named (%s)" % out)
out = slash("portraits pose pet next"); out = slash("portraits pose pet next")
check(E(P + '.model.anim') == 71 and "Sleep" in out, "and on: Sleep (%s)" % out)
check(E('AetherFramesDB.portraitPose.pet') == 71, "the pick is saved")
out = slash("portraits pose prev")
check(E(P + '.model.anim') == 5, "prev goes back")
out = slash("portraits pose 72")
check(E(P + '.model.anim') == 72 and "Sit" in out, "a number picks that one (%s)" % out)
out = slash("portraits pose 999")
check("no animation 999" in out and E('AetherFramesDB.portraitPose.pet') == 72, "one it hasn't: says so, keeps the pick")
# the model loads again (new pet, zone): the pose comes back
L.execute('local m = ' + P + '.model; m.anim = nil; EV.scripts.OnEvent(EV, "UNIT_PET", "player"); EV.scripts.OnEvent(EV, "UNIT_MODEL_CHANGED", "pet"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(E(P + '.model.anim') == 72, "the model loads again: the pose is played again")
out = slash("portraits pose off")
check(E(P + '.model.anim') == 0 and E('AetherFramesDB.portraitPose.pet') is None and "usual" in out, "off: back to the usual (%s)" % out)
L.execute('local m = ' + P + '.model; m.anim = nil; EV.scripts.OnEvent(EV, "UNIT_PET", "player"); EV.scripts.OnEvent(EV, "UNIT_MODEL_CHANGED", "pet"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(E(P + '.model.anim') is None, "and stays usual when it loads again")
L.execute(P + '.model.shown = false')
out = slash("portraits pose next")
check("No 3D portrait" in out, "no 3D portrait showing: says so")
print("ALL OK" if ok else "FAILED")
