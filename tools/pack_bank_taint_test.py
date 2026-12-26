# Dec 26 (user 14:20: the bank opened empty, "blocked from an action only
# available to the Blizzard UI"). A small model of WoW's "secure" rule on the
# game's own bag and bank code (ContainerFrame.lua, BankFrame.lua, 1.60.1):
# addon code that hides a VISIBLE bag window marks what its OnHide writes, and
# whoever reads that is refused the free first bank slot.
#   python3 pack_bank_taint_test.py [AetherPack.lua]   (the 1.12.7 file fails)
import sys
src = open("pack_test.py").read().split("def sections():")[0]
if len(sys.argv) > 1: src = src.replace("/home/claude/brand/AetherPack/AetherPack.lua", sys.argv[1])
i = src.index("L.execute(open(")     # just before the addon runs
MODEL = r'''
SECURE = true                       -- false: running as addon code
local function AsAddon(fn, ...) local was = SECURE; SECURE = false; fn(...); SECURE = was end
-- a script or function hook runs as addon code, and what called it goes on as before
MGR, MARK = {}, {}
local function W(k, v) MGR[k] = v; MARK[k] = not SECURE end
local function R(k) if MARK[k] then SECURE = false end return MGR[k] end
local function Vis(f) return f.on and (not f.up or f.up == "UI" or Vis(f.up)) end
local function BagFrame(name, up)
  local f = { on = false, up = up, id = 0, hooks = { OnShow = {}, OnHide = {} }, name = name }
  function f:IsShown() return self.on end
  function f:GetID() return self.id end
  function f:GetParent() return self.up end
  function f:GetFrameStrata() return "MEDIUM" end
  function f:SetFrameStrata() end
  function f:HookScript(k, fn) table.insert(self.hooks[k], fn) end
  function f:Fire(k)
    if k == "OnHide" then W("bagsShown", nil); Anchors() else W("bagsShown", nil) end
    SCRIPTS = (SCRIPTS or 0) + 1
    for _, h in ipairs(self.hooks[k]) do AsAddon(h, self) end
  end
  function f:Show() local v = Vis(self); self.on = true; if not v and Vis(self) then self:Fire("OnShow") end end
  function f:Hide() local v = Vis(self); self.on = false; if v then self:Fire("OnHide") end end
  function f:SetParent(p) local v = Vis(self); self.up = p; local n = Vis(self); if v and not n then self:Fire("OnHide") elseif n and not v then self:Fire("OnShow") end end
  _G[name] = f; return f
end
UIParent.on = true
function Anchors() if not R("bagsShown") then W("bagsShown", {}) end end
for n = 1, 7 do BagFrame("ContainerFrame" .. n, "UI") end
BagFrame("ContainerFrameCombinedBags", "UI")
NUM_CONTAINER_FRAMES = 7
COMBINED = true; GetCVarBool = function(n) return n == "combinedBags" and COMBINED end
W("dirty", true)
local function Generate(f, id) R("dirty"); W("dirty", false); W("bagsShown", nil); f.id = id; f:Show(); Anchors() end
local function Shown(id) for n = 1, 7 do local f = _G["ContainerFrame" .. n]; if f.on and f.id == id then return f end end end
local function Free() for n = 1, 7 do local f = _G["ContainerFrame" .. n]; if not f.on then return f end end end
function IsBagOpen(id) if ContainerFrameCombinedBags.on and id >= 0 and id <= 4 then return true end return Shown(id) ~= nil end
function OpenBag(id)
  if COMBINED and id >= 0 and id <= 4 then if not IsBagOpen(id) then Generate(ContainerFrameCombinedBags, 0) end
  elseif not Shown(id) and id <= 4 then Generate(Free(), id) end
end
function CloseBag(id) if COMBINED and id >= 0 then ContainerFrameCombinedBags:Hide() else local f = Shown(id); if f then f:Hide() end end end
function CloseBackpack() CloseBag(0) end
function ToggleBag(id) if IsBagOpen(id) then CloseBag(id) elseif COMBINED and id >= 0 then OpenBag(id) else Generate(Free(), id) end end
function ToggleBackpack() ToggleBag(0) end
function OpenBackpack() OpenBag(0) end
local function OpenAll() OpenBackpack(); if not COMBINED then for n = 1, 4 do OpenBag(n) end end end
local function AnyOpen() for n = 0, 4 do if IsBagOpen(n) then return true end end end
function OpenAllBags() if not AnyOpen() then OpenAll() end end
function CloseAllBags() CloseBackpack(); for n = 1, 4 do CloseBag(n) end end
function ToggleAllBags() if AnyOpen() then CloseAllBags() else OpenAll() end end
hooksecurefunc = function(name, fn) local o = _G[name]; _G[name] = function(...) local r = o(...); AsAddon(fn, ...); return r end end
-- the bank (BankFrameBaseMixin:OnShow, BankFrameMixin:PurchaseFirstSlot)
function Bank() SECURE = true; OpenAllBags(); BANKTYPE_MARKED = not SECURE; BOUGHT = SECURE; local ok = SECURE; SECURE = true; return ok end
function Clean() for k in pairs(MARK) do if MARK[k] then return k end end return "clean" end
function Key(fn, ...) SECURE = true; _G[fn](...); SECURE = true; Fire() end
'''
exec(src[:i])
L.execute(MODEL)
exec(src[i:])
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print("ok  " if good else "FAIL", label, got)
pack = lambda: bool(L.eval('AetherPackFrame.shown'))
for mode in ('true', 'false'):
    print('-- combined backpack:', mode)
    L.execute('COMBINED = %s; SECURE = false; EV.OnEvent(EV, "USE_COMBINED_BAGS_CHANGED"); Fire(); SECURE = true; for k in pairs(MARK) do MARK[k] = false end; AetherPackFrame:Hide()' % mode)
    expect('the bank buys the free first slot', L.eval('Bank()'), True); L.execute('Fire()')
    expect('nothing left marked', L.eval('Clean()'), 'clean')
    expect('AetherPack opened with it', pack(), True)
    expect("Blizzard's bags are closed", L.eval('IsBagOpen(0)'), False)
    L.execute('AetherPackFrame:Hide()')
    for want in (True, False, True): L.execute('Key("ToggleAllBags")'); expect('bag key: AetherPack', pack(), want)
    L.execute('AetherPackFrame:Hide()'); L.execute('Key("ToggleBackpack")'); expect('backpack button', pack(), True)
    L.execute('AetherPackFrame:Hide()'); L.execute('Key("OpenBag", 0)'); expect('something opens one bag', pack(), True)
    expect('the bank again, after all that', L.eval('Bank()'), True); L.execute('Fire()')
    L.execute('Key("ToggleBag", -2)')
    expect('keyring opens where you can see it', L.eval('(function() for n = 1, 7 do local f = _G["ContainerFrame"..n]; if f.on and f.id == -2 then return f.up == "UI" end end end)()'), True)
    expect('the bank with the keyring open', L.eval('Bank()'), True); L.execute('Fire()')
    L.execute('Key("ToggleBag", -2)'); expect('keyring closes', L.eval('IsBagOpen(-2)'), False)
    expect('the bank after the keyring', L.eval('Bank()'), True); L.execute('Fire()')
L.execute('COMBINED = true; SECURE = false; EV.OnEvent(EV, "USE_COMBINED_BAGS_CHANGED"); Fire(); SlashCmdList.AETHERPACK("replace off"); SECURE = true; AetherPackFrame:Hide(); Key("ToggleBackpack")')
expect("/pack replace off: Blizzard's backpack shows", L.eval('ContainerFrameCombinedBags.on and ContainerFrameCombinedBags.up == "UI"'), True)
expect('... and AetherPack stays closed', pack(), False)
L.execute('AetherPackFrame:Hide(); SlashCmdList.AETHERPACK("open"); SlashCmdList.AETHERPACK("open")'); expect("/pack open opens, and never closes", pack(), True)
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
