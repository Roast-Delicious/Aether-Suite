# Dec 7 (AetherSkins 1.23.1, user 17:19, "Pocket Litter"): the quest's own
# text (description, objectives, reward text, progress, greeting) is kept
# light on our dark page, like the headings are kept gold, and set again
# each time Blizzard fills a quest page.
import os, sys
from lupa import LuaRuntime
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
p3 = open(os.path.join(ROOT, 'AetherSkins/AetherSkins_Pass3.lua')).read()
a = p3.index('local HEADINGS'); b = p3.index("-- the map's quest list and details page")
L = LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
GOLD, TEXT = {1, 0.69, 0}, {0.9, 0.9, 0.9}
function T(o, k) return type(o) == "table" and rawget(o, k) or nil end
KEPT = {}
P = { KeepColor = function(fs, c) KEPT[fs] = c; fs.color = c end }
local FS = {}; FS.__index = FS
function FS.SetTextColor(s, r, g, b) s.color = {r, g, b} end
function NewFS() return setmetatable({}, FS) end
for _, n in ipairs({ "QuestInfoTitleHeader", "QuestInfoObjectivesHeader", "QuestInfoDescriptionText",
                     "QuestInfoObjectivesText", "QuestInfoRewardText", "QuestProgressText", "GreetingText" }) do _G[n] = NewFS() end
QuestInfoRewardsFrame = { Header = NewFS(), ItemChooseText = NewFS(), ItemReceiveText = NewFS() }
HOOKS = {}; hooksecurefunc = function(name, fn) HOOKS[name] = fn end
QuestInfo_Display = function() end
local SH = {}
QuestFrameDetailPanel = { HookScript = function(s, ev, fn) SH[ev] = fn end }
DETAIL_ONSHOW = function() return SH.OnShow end
C_Timer = { After = function(_, fn) fn() end }
''')
L.execute('local P3 = {}; _G.P3 = P3\n' + p3[a:b])
fails = 0
def check(name, ok):
    global fails; print(('ok   ' if ok else 'FAIL ') + name); fails += 0 if ok else 1
L.execute('P3.Headings()')
for n in ("QuestInfoDescriptionText", "QuestInfoObjectivesText", "QuestInfoRewardText", "QuestProgressText", "GreetingText"):
    check(n + " kept light", L.eval('KEPT[%s] == TEXT' % n))
check("reward 'You will receive' / 'Choose' kept light", L.eval('KEPT[QuestInfoRewardsFrame.ItemChooseText] == TEXT and KEPT[QuestInfoRewardsFrame.ItemReceiveText] == TEXT'))
check("headings still gold", L.eval('KEPT[QuestInfoTitleHeader] == GOLD and KEPT[QuestInfoObjectivesHeader] == GOLD'))
L.execute('QuestInfoDescriptionText:SetTextColor(0, 0, 0); HOOKS.QuestInfo_Display()')
check("Blizzard fills the page in black again: light again", tuple(L.eval('QuestInfoDescriptionText.color').values()) == (0.9, 0.9, 0.9))
L.execute('QuestInfoDescriptionText:SetTextColor(0, 0, 0); DETAIL_ONSHOW()()')
check("the detail page shows: light again", tuple(L.eval('QuestInfoDescriptionText.color').values()) == (0.9, 0.9, 0.9))
print("PASS" if not fails else "FAILED"); sys.exit(1 if fails else 0)
