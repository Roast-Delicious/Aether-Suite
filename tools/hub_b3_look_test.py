# AetherHub (Dec 15): the B3 window look shared by every Aether window and
# AetherSkins (user 08:12-09:14). Opaque windows stay opaque with a drifting
# mist; see-through ones (the HUD) stay see-through with no mist; the trim is
# the bars' (faded), the strip is inset with no gold line, no chevrons; one
# close button, centered in the strip, inset with a gold X; the mist driver
# runs only while a window with mist is open, about 20 times a second.
src = open('skins_minimap_test.py').read()
env = src.split("L.execute(open('/home/claude/brand/AetherSkins/AetherSkins.lua').read())")[0]
exec(env)
hub = open('/home/claude/brand/AetherHub/AetherHub.lua').read()
chunk = hub[hub.index('-- THE AETHER WINDOW LOOK'):hub.index('AetherHub_Decorate = AetherDecorate')]
L.execute(r'''
local idx = getmetatable(UIParent).__index
local _, M = debug.getupvalue(idx, 1)
if type(M) ~= 'table' then _, M = debug.getupvalue(idx, 2) end
M.IsVisible = function(s) local f = s; while f do if not f.shown then return false end; f = f.parent end; return true end
M.GetBackdrop = function(s) return s.bd end
M.SetBackdrop = function(s, b) s.bd = b end
M.GetBackdropColor = function(s) return unpack(s.bdc or {}) end
M.GetBackdropBorderColor = function(s) return unpack(s.bde or {}) end
GetPhysicalScreenSize = function() return 2560, 1600 end
AetherHubDB = {}
''')
L.execute(chunk + '\nAetherDecorateT = AetherDecorate')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval
def count(fr, pat): return E('(function() local n=0 for _,r in ipairs(%s.regs) do if r.texture and tostring(r.texture):find("%s") then n=n+1 end end return n end)()' % (fr, pat))

# 1. an opaque Aether window
L.execute(r'''
WIN = CreateFrame("Frame", "TestWin", UIParent); WIN.w, WIN.h = 400, 300
WIN.bd = {}; WIN.bdc = {0.05, 0.05, 0.08, 0.95}; WIN.bde = {0.3, 0.7, 1, 0.8}
AetherDecorateT(WIN, 26)
''')
check(E('WIN.bd') is None, "the old square backdrop is cleared")
check(E('WIN.regs[1].vc[4]') == 1, "opaque window: body fully opaque (0.95 -> 1)")
check(count('WIN', 'win_mist') == 2, "opaque window: two mist layers")
check(count('WIN', 'chev3d') == 0 and E('next(WIN.aetherChevrons)') is None, "no chevrons")
check(E('WIN.aetherStrip ~= nil') and E('WIN.aetherTitleH') == 26, "inset title strip made, title height kept")
pts = E('(function() local p = WIN.aetherStrip.points; return p[1][4] .. "," .. p[1][5] end)()')
check(pts == "0.96,-0.96", "strip runs right up to the border: just inside the outer line, one bar unit (Dec 15 09:43) (%s)" % pts)
check(E('WIN.aetherStrip.sub') == 1, "strip drawn over the fine inner line (sub 1 > 0), under the outer line (3)")
check(E('(function() for _, r in ipairs(WIN.regs) do if r.vc and r.vc[1] == 1 and r.vc[2] == 0.69 and r.vc[3] == 0 and r.layer == "BORDER" then return true end end return false end)()') is False,
      "no gold line under the title")
gold = E('(function() local n, a = 0, 0 for _, r in ipairs(WIN.regs) do if r.vc and r.vc[2] == 0.69 and r.layer == "OVERLAY" then n = n + 1; a = math.max(a, r.vc[4]) end end return n .. "/" .. a end)()')
check(gold == "16/0.5", "gold corner brackets: 4 corners x (thick + fine echo) x 2 arms, faded to 0.5 (%s)" % gold)
L.execute('WIN:SetBackdropBorderColor(1, 0, 0, 1)')
check(E('(function() for _, r in ipairs(WIN.regs) do if r.vc and r.vc[1] == 1 and r.vc[2] == 0 and r.vc[3] == 0 then return r.vc[4] end end end)()') == 0.42,
      "border color changes repaint the outer line, faded like the bars (0.42)")
check(E('select(4, WIN:GetBackdropBorderColor())') == 1, "GetBackdropBorderColor returns what was set")

# 2. a see-through window (the HUD meter)
L.execute(r'''
HUD = CreateFrame("Frame", nil, UIParent); HUD.w, HUD.h = 200, 120
HUD.bd = {}; HUD.bdc = {0.05, 0.05, 0.05, 0.3}; HUD.bde = {0.3, 0.7, 1, 1}
AetherDecorateT(HUD, 26)
''')
check(count('HUD', 'win_mist') == 0 and E('HUD.regs[1].vc[4]') == 0.3, "see-through window stays see-through, no mist")

# 3. the close button
L.execute('CL = AetherHub_CloseButton(WIN)')
pt = E('(function() local p = CL.points[1]; return p[1] .. "," .. p[3] .. "," .. p[4] .. "," .. p[5] end)()')
check(pt == "CENTER,TOPRIGHT,-17,-13.5", "close: centered top to bottom in the 26 strip, clear of the edge (%s)" % pt)
check(E('CL.aetherB3.kind') == "x" and "win_x_gold" in E('tostring(CL.aetherB3.sym.texture)'), "close: gold X cut in (win_x_gold)")
check(E('CL.aetherB3.box.w') == 14, "close: smaller box (14 in a 26 strip; Dec 15 09:26)")
check(-17 + 7 <= -10, "close: its right side 10 units in from the window's edge, past the gold corner (10 px)")
L.execute('CL.scripts.OnEnter()')
check(E('CL.aetherB3.box.alpha') == 0 and E('CL.aetherB3.rim') is None, "close: the gold X alone, no box or edge (Dec 22 08:44)")
check(E('CL.aetherB3.hot.shown') and not E('CL.aetherB3.sym.shown') and E('CL.aetherB3.glow.shown'), "close hover: bright gold over a soft glow")
L.execute('CL.scripts.OnLeave(); CL.scripts.OnClick()')
check(not E('CL.aetherB3.hot.shown') and not E('CL.aetherB3.glow.shown') and E('WIN.shown') is False, "close: back to rest; click hides the window")
L.execute('BARE = CreateFrame("Frame", nil, UIParent); AetherDecorateT(BARE, 0); CL2 = AetherHub_CloseButton(BARE)')
check(E('CL2.points[1][1]') == "TOPRIGHT", "no title strip: close sits in the top right corner")

# 4. the mist: drifting, still, off; the driver only while a window is open
L.execute('WIN:Show(); mt = AetherHub_MistFrames[WIN][1]; T0 = mt.tc[1]')
drv = 'mistDriverRef'
L.execute(r'''
for _, f in ipairs(FRAMES) do if f.scripts.OnUpdate then DRV = f end end
''')
check(E('DRV ~= nil and DRV.shown'), "drifting (default): one shared driver running")
L.execute('DRV.scripts.OnUpdate(DRV, 0.02)')
check(E('mt.tc[1]') == E('T0'), "throttled: nothing moves before 0.05 s (about 20 a second)")
L.execute('DRV.scripts.OnUpdate(DRV, 0.04)')
check(E('mt.tc[1]') > E('T0'), "the mist slides (texture coordinates move)")
L.execute('WIN:Hide(); HUD:Hide(); BARE:Hide(); DRV.scripts.OnUpdate(DRV, 0.1)')
check(E('DRV.shown') is False, "no window with mist open: the driver stops")
L.execute('WIN:Show(); WIN.scripts.OnShow()')
check(E('DRV.shown') is True, "a window opens: the driver starts again")
L.execute('AetherHubDB.mist = "still"; AetherHub_MistApply(); T1 = mt.tc[1]; DRV.scripts.OnUpdate(DRV, 0.5)')
check(E('DRV.shown') is False and E('mt.shown') is True, "still: mist shown, driver off")
L.execute('AetherHubDB.mist = "off"; AetherHub_MistApply()')
check(E('mt.shown') is False and E('AetherHub_MistFrames[WIN][2].shown') is False, "off: no mist")
L.execute('AetherHubDB.mist = nil; AetherHub_MistApply()')
check(E('mt.shown') is True and E('DRV.shown') is True, "back to drifting")
check(E('AetherHub_MistMode()') == "drift", "default is drifting")
# 5. mist tiles: the image repeats rather than stretching
check(abs((E('mt.tc[2]') - E('mt.tc[1]')) - 400 / 300) < 1e-6, "mist tile spans 300 units (400-wide window = 1.33 tiles)")
check(E('mt.texture') == "Interface\\AddOns\\AetherHub\\Media\\win_mist", "one shared mist image")
# 6. square everything (source)
check('local SQUARE = true' in hub and 'if SQUARE then' in hub, "Aether boxes and buttons square (Hub)")
sk = open('/home/claude/brand/AetherSkins/AetherSkins_Windows.lua').read()
check('local SQUARE = true' in sk, "Blizzard window boxes, buttons and tabs square (Skins)")
import os
for n in ('win_mist', 'win_x_gold', 'win_x_gold_hot', 'win_max_gold', 'win_max_gold_hot', 'win_min_gold', 'win_min_gold_hot'):
    check(os.path.exists('/home/claude/brand/AetherHub/Media/%s.tga' % n), "art: %s.tga" % n)

# 7. the mist floats right to left (Dec 15 11:19-11:29): both layers' left
# texture coordinate grows, so the image moves left; the near layer faster;
# up and down only a little, on slow waves
L.execute('AetherHubDB.mist = nil; AetherHub_MistApply(); WIN:Show(); la, lb = AetherHub_MistFrames[WIN][1], AetherHub_MistFrames[WIN][2]; A0, B0 = la.tc[1], lb.tc[1]; DRV.scripts.OnUpdate(DRV, 1.0)')
da, db = E('la.tc[1]') - E('A0'), E('lb.tc[1]') - E('B0')
check(da > 0 and db > 0, "both layers flow right to left (%.4f, %.4f tiles a second)" % (da, db))
check(abs(da - 1 / 18) < 0.01 and abs(db - 1 / 28) < 0.01 and da > db, "near layer crosses a tile in 18 s, far one in 28 s (depth)")
check(abs(E('la.tc[3]')) <= 4 / 300 + 1e-9, "up and down: a few units at most")
# 8. soft-edged reading pane (Dec 15 11:22-11:29)
L.execute('RP = CreateFrame("Frame", nil, UIParent); RP.w, RP.h = 300, 200; RP.bd = {}; RP.bdc = {0.05, 0.05, 0.08, 0.95}; RP.bde = {0.3, 0.7, 1, 1}; AetherDecorateT(RP, 26); NREG = #RP.regs; PANE = AetherHub_ReadingPane(RP)')
check(E('#PANE') == 9, "pane: a solid core, four fading edges, four soft corners")
check(E('PANE[1].points[1][4]') == 10 and E('PANE[1].points[1][5]') == -36 and E('PANE[1].points[2][4]') == -10 and E('PANE[1].points[2][5]') == 10,
      "reading pane: below the title strip, 10 in from the edges (the mist in the margins)")
check(all(E('PANE[%d].layer' % i) == "BACKGROUND" and E('PANE[%d].sub' % i) == -5 for i in range(1, 10)), "pane drawn above the mist (-6), below everything else")
check(E('PANE[2].h') == 7 and E('PANE[4].w') == 7, "edges fade over 7 units, outward (the core itself is solid)")
check(sum(1 for i in range(6, 10) if "win_soft_corner" in E('tostring(PANE[%d].texture)' % i)) == 4, "corners use the soft corner art")
check(E('PANE[1].vc[1]') == 0.05 and E('PANE[1].vc[4]') == 1, "pane in the window's own color, fully solid")
import os
check(os.path.exists('/home/claude/brand/AetherHub/Media/win_soft_corner.tga'), "art: win_soft_corner.tga")
hubsrc = open('/home/claude/brand/AetherHub/AetherHub.lua').read()
check('AetherHub_SoftPane(hub, SIDE_W + 16, -38, -14, 40)' in hubsrc, "the Hub's settings side reads on a soft pane")
for f in ('AetherItemID/AetherItemID.lua', 'AetherChat/AetherChat.lua', 'AetherLedger/AetherLedger_Tracker.lua', 'AetherLedger/AetherLedger_Travel.lua',
          'AetherLedger/AetherLedger.lua', 'AetherMacros/AetherMacros.lua', 'AetherCoords/AetherCoords.lua'):
    check('AetherHub_ReadingPane(' in open('/home/claude/brand/' + f).read(), "reading pane: " + f)
check('AetherHub_ReadingPane(' not in open('/home/claude/brand/AetherPack/AetherPack.lua').read(), "no pane in the Pack (user: its text was fine)")
check('AetherHub_SoftPane(f, 0, 0, 0, 0, c)' in open('/home/claude/brand/AetherSkins/AetherSkins_Windows.lua').read(), "Blizzard content areas: soft panes")
print("ALL OK" if ok else "SOME FAILED")
raise SystemExit(0 if ok else 1)
