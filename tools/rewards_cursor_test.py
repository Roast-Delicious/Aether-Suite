# Tracker reward card (user, Dec 1 03:38, option A) and the cursor glow
# (Dec 1 03:40, option D3). Light mocks.
import lupa
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
local M = {}
M.__index = function(t, k) return M[k] or (type(k) == "string" and k:match("^%u") and function() end or nil) end
FRAMES = {}
function New(parent) local o = setmetatable({ parent = parent, shown = true, pts = {}, scripts = {}, kids = {} }, M); FRAMES[#FRAMES+1] = o; if parent then table.insert(parent.kids, o) end; return o end
function M.CreateTexture(s) local t = New(s); return t end
function M.CreateFontString(s) local t = New(s); return t end
function M.SetText(s, t) s.text = t end
function M.SetTextColor(s, r, g, b) s.color = { r, g, b } end
function M.SetTexture(s, t) s.tex = t end
function M.SetVertexColor(s, r, g, b, a) s.vc = { r, g, b, a } end
function M.SetSize(s, w, h) s.w, s.h = w, h end
function M.SetWidth(s, w) s.w = w end
function M.SetHeight(s, h) s.h = h end
function M.GetHeight(s) return s.h end
function M.SetPoint(s, ...) s.pts[#s.pts+1] = { ... } end
function M.ClearAllPoints(s) s.pts = {} end
function M.Show(s) s.shown = true end
function M.Hide(s) s.shown = false end
function M.IsShown(s) return s.shown end
function M.SetScript(s, k, f) s.scripts[k] = f end
function M.HookScript(s, k, f) s.scripts[k] = f end
function M.GetEffectiveScale() return 0.8 end
function M.RegisterEvent() end
CreateFrame = function(kind, name, parent) local f = New(parent); if name then _G[name] = f end; return f end
UIParent = New()
hooksecurefunc = function(t, k, f) local o = t[k]; t[k] = function(...) local r = o(...); f(...); return r end end
''')
# ---- the reward card
L.execute(r'''
AetherLedgerDB = {}
AetherLedger_Data = { [12] = { "The People's Militia", 9, 12, 1436, 56.3, 47.5, "Gryan Stoutmantle", "A", 0, 0, 17, 3 },
                      [99] = { "Lone Quest", 9, 10, 1436, 1, 1, "Bob", "A", 0, 0, 10, 1 } }
C_QuestLog = { GetLogIndexForQuestID = function(id) if id == 12 or id == 99 then return 3 end end,
  GetTitleForQuestID = function(id) return AetherLedger_Data[id][1] end,
  GetInfo = function() return { level = 12 } end, SetSelectedQuest = function(id) SEL = id end }
GetQuestLogRewardXP = function(id) return id == 12 and 1450 or 0 end
GetQuestLogRewardMoney = function(id) return id == 12 and 4520 or 0 end
GetNumQuestLogRewards = function(id) return id == 12 and 1 or 0 end
GetQuestLogRewardInfo = function(i, id) return "Militia Badge", 1001, 1, 1 end
GetNumQuestLogChoices = function(id) return id == 12 and 3 or 0 end
local CH = { { "Militia Gloves", 2 }, { "Militia Sash", 2 }, { "Militia Staff", 3 } }
GetQuestLogChoiceInfo = function(i, id) return CH[i][1], 2000 + i, 1, CH[i][2] end
ITEM_QUALITY_COLORS = { [1] = { r = 1, g = 1, b = 1 }, [2] = { r = 0.12, g = 1, b = 0 }, [3] = { r = 0, g = 0.44, b = 0.87 } }
GetCoinTextureString = function(m) return "45s 20c" end
BreakUpLargeNumbers = function(n) return n == 1450 and "1,450" or tostring(n) end
GameTooltip = New(); GameTooltip.shown = false; function GameTooltip:GetOwner() return nil end
-- the tracker: one module with two quest blocks
function MakeBlock(id) local b = New(UIParent); b.id = id; b.HeaderText = New(b); b.UpdateHighlight = function(self) end; return b end
B12, B99, B5 = MakeBlock(12), MakeBlock(99), MakeBlock(5)
QuestObjectiveTracker = { usedBlocks = { tmpl = { [12] = B12, [99] = B99, [5] = B5 } }, Update = function() end }
''')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Rewards.lua').read())
L.execute('for _,f in ipairs(FRAMES) do if f.scripts.OnEvent then f.scripts.OnEvent(f, "PLAYER_LOGIN") end end')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
def texts():
    out = []
    for o in L.eval('AetherLedgerRewardCard').kids.values():
        if o.shown and o.text: out.append(o.text)
    return out
L.execute('B12.isHighlighted = true; B12:UpdateHighlight()')
card = L.eval('AetherLedgerRewardCard')
check(card is not None and card.shown, "point at a quest in the tracker: the card shows")
t = texts()
for want in ["The People's Militia", "Level 12", "1,450 XP", "45s 20c", "Choose one:", "Militia Gloves", "Militia Staff", "You'll also get:", "Militia Badge", "Leads to 2 more quests, up to level 17"]:
    check(want in t, "card shows: " + want)
qual = {o.text: tuple(o.color.values()) for o in card.kids.values() if o.text in ("Militia Gloves", "Militia Staff") and o.color}
check(qual.get("Militia Gloves") == (0.12, 1, 0) and qual.get("Militia Staff") == (0, 0.44, 0.87), "item names in their quality color")
check(L.eval('AetherLedgerRewardCard.pts[1][1] == "TOPRIGHT" and AetherLedgerRewardCard.pts[1][2] == B12 and AetherLedgerRewardCard.pts[1][3] == "TOPLEFT"'), "left of the tracker, level with the quest")
L.execute('B12.isHighlighted = false; B12:UpdateHighlight()')
check(not card.shown, "mouse leaves: the card hides")
L.execute('B99.isHighlighted = true; B99:UpdateHighlight()')
t = texts()
check("Rewards" in t and "none listed" in t and not any(x.startswith("Leads to") for x in t), "no rewards, no chain: says so, no chain line")
L.execute('B99.isHighlighted = false; B99:UpdateHighlight(); B5.isHighlighted = true; B5:UpdateHighlight()')
check(not card.shown, "a quest not in your log: no card")
L.execute('B5.isHighlighted = false; B5:UpdateHighlight(); AetherLedger_Rewards.Toggle(false); B12.isHighlighted = true; B12:UpdateHighlight()')
check(not card.shown and L.eval('AetherLedgerDB.rewardCard') is False, "switched off: no card")
# ---- the cursor glow
L.execute(r'''
AetherSkinsDB = {}
CX, CY = 500, 300; GetCursorPosition = function() return CX, CY end
LOOK = false; IsMouselooking = function() return LOOK end
GetPhysicalScreenSize = function() return 2560, 1440 end
''')
L.execute(open('/home/claude/brand/AetherSkins/AetherSkins_Cursor.lua').read())
L.execute('for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 0.01) end end')
g = L.eval('AetherSkinsCursorGlow')
check(g.shown, "glow on by default, under the pointer")
pt = g.pts[1]
PX = 768 / 1440
check(pt[1] == "CENTER" and abs(pt[4] - (500 + 7 * PX) / 0.8) < 1e-6 and abs(pt[5] - (300 - 6 * PX) / 0.8) < 1e-6, "centered under the hand, in UI units (%s, %s)" % (pt[4], pt[5]))
check(abs(g.w - 48 * PX / 0.8) < 1e-6, "48 real pixels across on a 1440p screen (%s units)" % g.w)
tex = g.kids[1]
check(tex.tex.endswith("cursor_glow") and tuple(round(v, 2) for v in tex.vc.values()) == (0.47, 0.75, 1, 0.35), "light blue glow texture")
L.execute('LOOK = true; for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 0.01) end end')
check(not g.shown, "hidden while turning the camera")
L.execute('LOOK = false; AetherSkins_CursorGlow(false); for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 0.01) end end')
check(not g.shown and L.eval('AetherSkinsDB.cursorGlow') is False, "switched off: hidden")
L.execute('AetherSkins_CursorGlow(true); for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 0.01) end end')
check(g.shown and L.eval('AetherSkinsDB.cursorGlow') is None, "back on (nil = on)")
L.execute('AetherSkins_CursorGlowSize(80); for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 0.01) end end')
check(abs(g.w - 80 * PX / 0.8) < 1e-6 and L.eval('AetherSkinsDB.cursorSize') == 80, "size slider: 80 px")
L.execute('AetherSkins_CursorGlowSize(500)'); check(L.eval('AetherSkinsDB.cursorSize') == 128, "size capped at 128")
L.execute('AetherSkins_CursorGlowSize(48)'); check(L.eval('AetherSkinsDB.cursorSize') is None, "back to 48 = default (nil)")
print("ALL OK" if ok else "FAILED")
