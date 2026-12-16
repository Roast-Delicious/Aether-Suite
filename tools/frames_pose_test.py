# Portrait poses (user Dec 16 07:02, "Go ahead and create the command"):
# /af portraits pose [who] next|prev|<id>|off steps through the animations the
# model has; the pick is saved and played again whenever the model loads.
src = open('frames_portrait_test.py').read()
exec(src.split("ok = True")[0])
L.execute(r'''
OUT = {}; print = function(...) local t = {} for i = 1, select("#", ...) do t[#t + 1] = tostring(select(i, ...)) end OUT[#OUT + 1] = table.concat(t, " ") end
-- the pet's model: a bird with a few animations
HAS = { [0] = true, [4] = true, [5] = true, [71] = true, [72] = true, [74] = true }
PETNAME = "Johnson"; tinsert = tinsert or table.insert; UISpecialFrames = UISpecialFrames or {}
local oldUnitName = UnitName
UnitName = function(u) if u == "pet" then return PETNAME end return oldUnitName and oldUnitName(u) or "Sauce" end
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
check(E('AetherFramesDB.portraitPose.pets.Johnson') == 71, "the pick is saved, for Johnson")
out = slash("portraits pose prev")
check(E(P + '.model.anim') == 5, "prev goes back")
out = slash("portraits pose 72")
check(E(P + '.model.anim') == 72 and "Sit" in out, "a number picks that one (%s)" % out)
out = slash("portraits pose 999")
check("no animation 999" in out and E('AetherFramesDB.portraitPose.pets.Johnson') == 72, "one it hasn't: says so, keeps the pick")
# the model loads again (new pet, zone): the pose comes back
L.execute('local m = ' + P + '.model; m.anim = nil; EV.scripts.OnEvent(EV, "UNIT_PET", "player"); EV.scripts.OnEvent(EV, "UNIT_MODEL_CHANGED", "pet"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(E(P + '.model.anim') == 72, "the model loads again: the pose is played again")
out = slash("portraits pose off")
check(E(P + '.model.anim') == 0 and E('AetherFramesDB.portraitPose.pets.Johnson') is None and "usual" in out, "off: back to the usual (%s)" % out)
L.execute('local m = ' + P + '.model; m.anim = nil; EV.scripts.OnEvent(EV, "UNIT_PET", "player"); EV.scripts.OnEvent(EV, "UNIT_MODEL_CHANGED", "pet"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(E(P + '.model.anim') is None, "and stays usual when it loads again")
# per pet: another pet doesn't get Johnson's pose
out = slash("portraits pose 71")
L.execute('PETNAME = "Grumble"; local m = ' + P + '.model; m.anim = nil; EV.scripts.OnEvent(EV, "UNIT_PET", "player"); EV.scripts.OnEvent(EV, "UNIT_MODEL_CHANGED", "pet"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(E(P + '.model.anim') is None, "another pet keeps its own (usual) animation")
L.execute('PETNAME = "Johnson"; local m = ' + P + '.model; m.anim = nil; EV.scripts.OnEvent(EV, "UNIT_PET", "player"); EV.scripts.OnEvent(EV, "UNIT_MODEL_CHANGED", "pet"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(E(P + '.model.anim') == 71, "Johnson back: his pose again")
# the old one-for-all pick moves to the pet out
L.execute('AetherFramesDB.portraitPose = { pet = 4 }; local m = ' + P + '.model; m.anim = nil; EV.scripts.OnEvent(EV, "UNIT_MODEL_CHANGED", "pet"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(E('AetherFramesDB.portraitPose.pets.Johnson') == 4 and E('AetherFramesDB.portraitPose.pet') is None and E(P + '.model.anim') == 4,
      "a pose saved the old way moves to the pet out (Johnson's Walk)")
# the window (its preview models play animations, as the game's do)
L.execute('''
local cf = CreateFrame
CreateFrame = function(kind, ...)
  local f = cf(kind, ...)
  if kind == "PlayerModel" then f.SetAnimation = function(self, id) self.anim = id end end
  return f
end''')
out = slash("portraits pose")
W = 'AetherFrames_PoseTest'
check(E(W + '.Window().shown'), "/af portraits pose opens the window")
check(E('AetherFrames_PoseTest.Window().title.text') == "Johnson's portrait pose", "titled for the pet")
lst = E(W + '.List()'); lst = [lst[i] for i in range(1, len(lst) + 1)]
check(lst == [0, 4, 5, 71, 72, 74], "Usual first, then his animations: %s" % lst)
cells = W + '.Cells()'
labels = [E(cells + '[%d].label.text' % i) for i in range(1, 7)]
check(labels == ["Usual", "Walk", "Run", "Sleep", "Sit", "Roar"], "each named: %s" % labels)
check(E(cells + '[2].model.anim') == 4 and E(cells + '[4].model.anim') == 71, "each preview plays its animation")
check(E(cells + '[2].sel.shown') and not E(cells + '[1].sel.shown'), "his pick glows (Walk)")
check(not E(cells + '[7].shown'), "the empty cells are hidden")
L.execute('local c = ' + cells + '[5]; c.scripts.OnClick(c)')
check(E('AetherFramesDB.portraitPose.pets.Johnson') == 72 and E(P + '.model.anim') == 72 and E(cells + '[5].sel.shown') and not E(cells + '[2].sel.shown'),
      "click Sit: saved for Johnson, his portrait sits, Sit glows")
L.execute('local c = ' + cells + '[1]; c.scripts.OnClick(c)')
check(E('AetherFramesDB.portraitPose.pets.Johnson') is None and E(P + '.model.anim') == 0, "Usual: back to his own animation")
check(not E(W + '.Window().prev.shown'), "one page: no page arrows")
# more than 9: pages
L.execute('for i = 100, 110 do HAS[i] = true end; ' + W + '.Window():Hide(); AetherFrames_PoseWindow()')
check(E(W + '.Window().next.shown') and E(W + '.Window().pageText.text') == "Page 1 of 2", "more than 9: pages (%s)" % E(W + '.Window().pageText.text'))
L.execute('local b = ' + W + '.Window().next; b.scripts.OnClick(b)')
check(E(W + '.Page()') == 2 and E(cells + '[1].label.text') == "#103", "the next page (%s)" % E(cells + '[1].label.text'))
L.execute(W + '.Window():Hide()')
L.execute(P + '.model.shown = false')
out = slash("portraits pose next")
check("No 3D portrait" in out, "no 3D portrait showing: says so")
print("ALL OK" if ok else "FAILED")
