# Dec 29 (user 03:05: "not sure how to close the reagent notifications"): the
# game's "You've obtained a reagent bag!" box has no X and waits for Blizzard's
# bag window, which AetherPack keeps hidden. A small model of that tutorial
# (BagTutorialUtil.lua, HelpTip.lua, EventRegistry; 1.60.1).
#   python3 pack_reagent_tip_test.py [AetherPack.lua] [Interface/AddOns]
# With the game's own source folder as the second argument, its real files run
# instead of the model.
import sys
src = open("pack_test.py").read().split("def sections():")[0]
if len(sys.argv) > 1: src = src.replace("/home/claude/brand/AetherPack/AetherPack.lua", sys.argv[1])
GAME = sys.argv[2] if len(sys.argv) > 2 else None
i = src.index("L.execute(open(")
BASE = r'''
FLAG = {}; LE_FRAME_TUTORIAL_EQUIP_REAGENT_BAG = 99
function SetCVarBitfield(c, f, v) FLAG[c .. f] = v end
function GetCVarBitfield(c, f) return FLAG[c .. f] or false end
Enum = Enum or {}; Enum.BagIndex = Enum.BagIndex or { ReagentBag = 5 }
LOADED = {}; EventUtil = { ContinueOnVariablesLoaded = function(fn) if CVARS then fn() else LOADED[#LOADED+1] = fn end end }
C_CVar = { AreCVarsLoaded = function() return CVARS end }
CB = {}
EventRegistry = {}
function EventRegistry:RegisterCallback(e, fn, o) CB[e] = CB[e] or {}; CB[e][o] = fn end
function EventRegistry:UnregisterCallback(e, o) if CB[e] then CB[e][o] = nil end end
EventRegistry.RegisterFrameEventAndCallback = EventRegistry.RegisterCallback
EventRegistry.UnregisterFrameEventAndCallback = EventRegistry.UnregisterCallback
function Event(e, ...) for o, fn in pairs(CB[e] or {}) do fn(o, ...) end end
TIP = {}; HelpTip = { ButtonStyle = {}, Point = {}, Alignment = {} }
function HelpTip:Show(_, info) TIP[info.system] = info.text end
function HelpTip:HideAllSystem(s) TIP[s] = nil; HID = (HID or 0) + 1 end
function HelpTip:IsShowingAnyInSystem(s) return TIP[s] ~= nil end
TUTORIAL_REAGENT_BAG_STEP_1 = "obtained"; TUTORIAL_REAGENT_BAG_STEP_2 = "step 2"
HASBAG = false
function IsAnyStandardHeldBagOpen() return false end      -- parked: never open
function CreateFromMixins(...) local o = {} for n = 1, select("#", ...) do for k, v in pairs((select(n, ...))) do o[k] = v end end return o end
function CreateAndInitFromMixin(m, ...) local o = CreateFromMixins(m); o:Init(...); return o end
function tContains(t, v) for _, x in ipairs(t) do if x == v then return true end end return false end
ContainerFrame_GetContainerNumSlots = function() return 0 end
TutorialManager = {}
function TutorialManager:CheckHasCompletedFrameTutorial(f, fn)
  EventUtil.ContinueOnVariablesLoaded(function() fn(GetCVarBitfield("closedInfoFrames", f)) end)
end
'''
MODEL = r'''
BagTutorialQueue = { queue = {} }
TutorialManager:CheckHasCompletedFrameTutorial(LE_FRAME_TUTORIAL_EQUIP_REAGENT_BAG, function(done)
  if done then return end
  local t = { GetSystem = function() return "TutorialReagentBag" end }
  BagTutorialQueue.queue[1] = t
  EventRegistry:RegisterCallback("BAG_UPDATE_DELAYED", function(self)
    if HASBAG then HelpTip:Show(nil, { system = "TutorialReagentBag", text = "obtained" }) end
  end, t)
end)
'''
def world(replace=True, late=False, early=False, seen=False):
    env = {}
    exec(src[:i], env)
    L = env["L"]
    L.execute(BASE)
    L.execute("CVARS=false; REPLACE=%s" % str(replace).lower())
    if seen: L.execute('FLAG["closedInfoFrames99"]=true')
    if GAME:
        for f in ("StateMachineUtil", "StateMachineTutorialUtil", "BagTutorialUtil", "Blizzard_TutorialReagentBag"):
            L.execute(open(GAME + "/Blizzard_Tutorials/" + f + ".lua").read())
        L.execute("function BagTutorialBaseMixin:HasItemInInventory() return HASBAG end")
        # the mixin was copied before this line, so patch the live one too
        L.execute('LOADED[#LOADED+1]=function() for _,t in ipairs(BagTutorialQueue.queue) do t.HasItemInInventory=function() return HASBAG end end end')
    else:
        L.execute(MODEL)
    go = 'CVARS=true; for _,f in ipairs(LOADED) do f() end LOADED={}'
    if not late: L.execute(go)
    if early: L.execute('HASBAG=true; Event("BAG_UPDATE_DELAYED")')
    L.execute("AetherPackDB={replace=REPLACE}")
    exec(src[i:], env)
    if late: L.execute(go)
    return L
bad = 0
def check(what, ok):
    global bad
    print(("ok   " if ok else "FAIL ") + what); bad += not ok
UPD = 'HASBAG=true; Event("BAG_UPDATE_DELAYED")'
box = 'TIP["TutorialReagentBag"]'
L = world(); L.execute(UPD)
check("a new reagent bag: no box", L.eval(box) is None)
check("seen, so the next login doesn't ask", L.eval('FLAG["closedInfoFrames99"]') is True)
check("no box up: the game's tips are left alone", L.eval("HID") is None)
L = world(late=True); L.execute(UPD)
check("settings arriving after login: no box", L.eval(box) is None)
L = world(early=True)
check("a box already up at login goes away", L.eval(box) is None)
L.execute(UPD); check("and stays away", L.eval(box) is None)
L = world(seen=True); L.execute(UPD)
check("a character that's done with it: no box, no error", L.eval(box) is None)
L = world(replace=False); L.execute(UPD)
check("Pack not standing in for the bags: the game's tip is untouched",
      L.eval(box) == "obtained" and L.eval('FLAG["closedInfoFrames99"]') is None)
L.execute('SlashCmdList["AETHERPACK"]("replace on")')
check("Pack takes over with the box up: it goes away", L.eval(box) is None)
sys.exit(1 if bad else 0)
