# Tracker reward card (user, Dec 1 03:38, option A); Dec 1 06:21: it stays
# open while you move onto it (option B) and judges items by your key stats.
# Light mocks.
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
function M.SetShown(s, v) s.shown = v and true or false end
function M.SetScript(s, k, f) s.scripts[k] = f end
function M.HookScript(s, k, f) s.scripts[k] = f end
function M.GetEffectiveScale() return 0.8 end
function M.RegisterEvent() end
CreateFrame = function(kind, name, parent) local f = New(parent); if name then _G[name] = f end; return f end
UIParent = New()
NOW = 100; GetTime = function() return NOW end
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
def tick(dt):
    L.execute('NOW = NOW + %f; local c = AetherLedgerRewardCard; if c.scripts.OnUpdate then c.scripts.OnUpdate(c, %f) end' % (dt, dt))
tick(0.2)
check(card.shown, "mouse leaves the quest: the card waits (you may be moving onto it)")
L.execute('function AetherLedgerRewardCard:IsMouseOver() return OVER end; OVER = true')
tick(1.0)
check(card.shown, "mouse on the card: it stays open")
L.execute('OVER = false; ALT = true; IsAltKeyDown = function() return ALT end')
tick(2.0)
check(card.shown, "Alt held: it stays open")
L.execute('ALT = false')
tick(0.05); check(card.shown, "... then a moment's grace (0.1 s)")
tick(0.1)
check(not card.shown, "mouse off the quest and the card: the card hides")
# Dec 20 07:28 (user): "it lingers too long ... otherwise, it should disappear": leaving the quest
# away from the card closes it at once; crossing the gap onto the card gets a quarter second
L.execute("""
CUR = { 900, 500 }
GetCursorPosition = function() return CUR[1], CUR[2] end
B12.GetLeft = function() return 600 end
B12.isHighlighted = true; B12:UpdateHighlight()
AetherLedgerRewardCard.GetTop = function() return 520 end
AetherLedgerRewardCard.GetBottom = function() return 400 end
AetherLedgerRewardCard.GetEffectiveScale = function() return 1 end
OVER = false
""")
check(card.shown, "(card open on quest 12)")
L.execute('CUR = { 700, 300 }; B12.isHighlighted = false; B12:UpdateHighlight()')
tick(0.02)
check(not card.shown, "mouse off the quest, away from the card: gone at once")
L.execute('NOW = NOW + 5; CUR = { 900, 500 }; B12.isHighlighted = true; B12:UpdateHighlight()')
L.execute('CUR = { 598, 470 }; B12.isHighlighted = false; B12:UpdateHighlight()')
tick(0.15); check(card.shown, "crossing the gap onto the card: a quarter second to reach it")
L.execute('OVER = true'); tick(1.0); check(card.shown, "...and on the card it stays")
L.execute('OVER = false'); tick(0.02); tick(0.12); check(not card.shown, "...off the card: gone a tenth of a second later")
L.execute('GetCursorPosition = nil; B12.GetLeft = nil; NOW = NOW + 5')
L.execute('B99.isHighlighted = true; B99:UpdateHighlight()')
t = texts()
check("Rewards" in t and "none listed" in t and not any(x.startswith("Leads to") for x in t), "no rewards, no chain: says so, no chain line")
L.execute('B99.isHighlighted = false; B99:UpdateHighlight(); B5.isHighlighted = true; B5:UpdateHighlight()')
check(not card.shown, "a quest not in your log: no card")
L.execute('B5.isHighlighted = false; B5:UpdateHighlight(); AetherLedger_Rewards.Toggle(false); B12.isHighlighted = true; B12:UpdateHighlight()')
check(not card.shown and L.eval('AetherLedgerDB.rewardCard') is False, "switched off: no card")
# ---- key stats (Dec 1 06:21): items judged against your gear
L.execute(r"""
AetherLedger_Rewards.Toggle(true)
GetQuestLogItemLink = function(kind, i) return kind .. i end
JUDGE = { choice1 = { usable = true, score = 5, mine = 4, change = 0.25, slot = "Hands", kind = "Leather", statsText = "+3 Agi", sell = 50 },
          choice2 = { usable = false, reason = "Mail", score = 9, mine = 4, change = 1.2, slot = "Feet", kind = "Mail", statsText = "+3 Sta", sell = 90 },
          choice3 = { usable = true, score = 2, mine = 6, change = -0.67, slot = "Two-Hand", kind = "Staff", statsText = "+2 Int", sell = 30 } }
AetherItemID_Stats = { Judge = function(link) return JUDGE[link] end }
B12.isHighlighted = true; B12:UpdateHighlight()
""")
t = texts()
check("25% better" in t and "can't use" in t and "67% worse" in t, "verdicts: better / can't use / worse")
check("BEST FOR YOU" in t, "the best usable upgrade is tagged")
check(any(x.startswith("Can't use yet: Mail") for x in t), "why you can't use one")
L.execute('JUDGE.choice1.change = -0.1; B12.isHighlighted = false; B12:UpdateHighlight(); B12.isHighlighted = true; B12:UpdateHighlight()')
t = texts()
check("BEST FOR YOU" not in t and "sells best" in t and "Nothing here beats your gear: take the one that sells best." in t,
      "nothing beats your gear: the one that sells best")
L.execute('JUDGE.choice3 = nil; B12.isHighlighted = false; B12:UpdateHighlight(); B12.isHighlighted = true; B12:UpdateHighlight()')
check("checking..." in texts(), "an item the game hasn't sent yet: checking...")
# Dec 1 06:43: Forever has no GetCoinTextureString: the card said "1100"
L.execute('GetCoinTextureString = nil; AetherLedger_Rewards.Toggle(true); B12.isHighlighted = false; B12:UpdateHighlight(); B12.isHighlighted = true; B12:UpdateHighlight()')
t = texts()
check(any("45" in x and "UI-SilverIcon" in x and "20" in x and "UI-CopperIcon" in x for x in t) and "4520" not in t,
      "no coin function in the game: 45 silver 20 copper with coin icons, not 4520")
# Dec 2 15:19: the card waits on a quest; a swipe past never opens it. Dec 20 07:28 (user: "shows up
# a bit too early"): 0.7 s (was 0.4); just after a card, the next quest waits 0.3 s (was at once:
# sweeping down the tracker flashed each card)
L.execute('AetherLedger_Rewards.Hide(); NOW = NOW + 5; TQ = {}; C_Timer = { After = function(d, f) TQ[#TQ + 1] = { d = d, f = f } end }')
L.execute('B12.isHighlighted = true; B12:UpdateHighlight()')
check(not L.eval('AetherLedgerRewardCard and AetherLedgerRewardCard:IsShown()') and L.eval('TQ[1].d') == 0.7, "pointing at a quest: waits 0.7 s first")
L.execute('B12.isHighlighted = false; B12:UpdateHighlight(); TQ[1].f()')
check(not L.eval('AetherLedgerRewardCard and AetherLedgerRewardCard:IsShown()'), "swiped past (gone before 0.7 s): never opens")
L.execute('TQ = {}; B12.isHighlighted = true; B12:UpdateHighlight(); TQ[1].f()')
check(L.eval('AetherLedgerRewardCard:IsShown()') is True, "rested 0.7 s: opens")
L.execute('TQ = {}; B12.isHighlighted = false; B12:UpdateHighlight(); B99.isHighlighted = true; B99:UpdateHighlight()')
check(len(L.eval('TQ')) == 1 and L.eval('TQ[1].d') == 0.3, "just after a card: the next quest waits 0.3 s")
L.execute('B99.isHighlighted = false; B99:UpdateHighlight(); TQ[1].f()')
tick(0.3)
check(not L.eval('AetherLedgerRewardCard:IsShown()'), "passing over the next quest (gone before 0.3 s): no card, and quest 12's closed")
L.execute('TQ = {}; B99.isHighlighted = true; B99:UpdateHighlight(); TQ[1].f()')
check(L.eval('AetherLedgerRewardCard:IsShown()') is True, "rested on the next quest: its card opens")
L.execute('C_Timer = nil; B99.isHighlighted = false; B99:UpdateHighlight(); AetherLedger_Rewards.Hide()')
# Ledger 1.27.8 (Dec 14, Blocked action x138 ... Button:SetPassThroughButtons()): in combat the
# quest log isn't touched: no SetSelectedQuest; the last rewards read are reused, and a quest
# never read before says "after the fight".
L.execute('InCombatLockdown = function() return true end; SEL = nil')
# quest 5 joins the log (the mock log only had 12 and 99)
L.execute('local f = C_QuestLog.GetLogIndexForQuestID; C_QuestLog.GetLogIndexForQuestID = function(id) if id == 5 then return 4 end return f(id) end')
L.execute('AetherLedger_Data[5] = { "Fresh Quest", 9, 10, 1436, 1, 1, "Ann", "A", 0, 0, 10, 1 }')
r = L.eval('AetherLedger_Rewards.Get(12)')
check(L.eval('SEL') is None, "in combat: the quest log's selection isn't touched")
check(r is not None and r.xp == 1450, "...and the rewards read before come back (1,450 XP)")
check(L.eval('AetherLedger_Rewards.Get(5)') is None, "...a quest never read before gives nothing yet")
L.execute('B5.isHighlighted = true; B5:UpdateHighlight()')
check("after the fight" in texts(), "...and its card says the rewards show after the fight")
L.execute('B5.isHighlighted = false; B5:UpdateHighlight(); AetherLedger_Rewards.Hide(); InCombatLockdown = nil')
L.execute('AetherLedger_Rewards.Get(5)')
check(L.eval('SEL') == 5, "out of combat: read as before")
print("ALL OK" if ok else "FAILED")
