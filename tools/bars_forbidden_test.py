# AetherBars 1.14.6 (user error Nov 29 09:13): walking every frame met an aura
# button from Blizzard_AuraContainerFrameProviders on which even IsObjectType
# errors ("forbidden object"). The frame checks now skip such frames.
from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True)
src = open('/home/claude/brand/AetherBars/AetherBars.lua').read()
a = src.index('local function IsActionButton'); b = src.index('local function StyleAll')
L.execute(r'''
local function Bad() error("calling 'IsObjectType' on bad self (Attempt to access forbidden object from code tainted by an AddOn)") end
BAD = setmetatable({}, {__index=function() return Bad end})
local function F(kind, name, extra) local f = {kind=kind, name=name}
  for k,v in pairs(extra or {}) do f[k]=v end
  f.IsForbidden=function() return false end
  f.IsObjectType=function(s,t) return s.kind==t end
  f.GetName=function(s) return s.name end
  f.GetAttribute=function() return nil end
  return f end
BTN = F("CheckButton", "MyBarButton1", {action=5, icon={}})
NOICON = F("CheckButton", nil, {action=5})
XP = F("StatusBar", "MainMenuExpBar")
OTHER = F("StatusBar", "CastingBar")
''' + src[a:b] + r'''
R = {}
R.bad_btn = IsActionButton(BAD); R.bad_xp = IsXPBar(BAD)
R.btn = IsActionButton(BTN); R.noicon = IsActionButton(NOICON)
R.xp = IsXPBar(XP); R.other = IsXPBar(OTHER); R.btn_xp = IsXPBar(BTN)
''')
ok = True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
R = L.globals().R
expect("forbidden aura button: skipped, no error", R.bad_btn, False)
expect("forbidden frame in the XP search: skipped, no error", R.bad_xp, False)
expect("real action button still found", R.btn, True)
expect("button without an icon isn't one", R.noicon, False)
expect("XP bar still found by name", R.xp, True)
expect("other status bars aren't the XP bar", R.other, False)
expect("a button isn't the XP bar", R.btn_xp, False)
print("ALL OK" if ok else "SOME FAILED")
