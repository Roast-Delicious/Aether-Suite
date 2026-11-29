# AetherSkins 1.6.11 (Nov 29, user pick B + "!"): quest items in the loot
# window get the quest-blue edge and a "Quest Item" label; items that start a
# quest also get the "!" badge; other rows stay as they are, and a reused row
# loses the marks when it shows an ordinary item.
import lupa.lua51 as l
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
local function Obj(kind)
  local o = {kind=kind, shown=true, pts={}, regions={}, children={}}
  return setmetatable(o, {__index=function(t,k)
    if k=="Show" then return function(s) s.shown=true end end
    if k=="Hide" then return function(s) s.shown=false end end
    if k=="SetShown" then return function(s,v) s.shown=v and true or false end end
    if k=="IsShown" then return function(s) return s.shown end end
    if k=="SetText" then return function(s,x) s.text=x end end
    if k=="GetText" then return function(s) return s.text end end
    if k=="SetTextColor" then return function(s,r,g,b) s.color={r,g,b} end end
    if k=="GetTextColor" then return function(s) local c=s.color or {1,1,1}; return c[1],c[2],c[3] end end
    if k=="SetVertexColor" then return function(s,r,g,b,a) s.vc={r,g,b,a} end end
    if k=="SetPoint" then return function(s,...) s.pts[#s.pts+1]={...} end end
    if k=="GetObjectType" then return function(s) return s.kind end end
    if k=="GetRegions" then return function(s) return unpack(s.regions) end end
    if k=="GetFrameLevel" then return function() return 1 end end
    if k=="SetFont" then return function() return true end end
    if k=="CreateTexture" then return function(s) local x=Obj("Texture"); s.regions[#s.regions+1]=x; return x end end
    if k=="CreateFontString" then return function(s) local x=Obj("FontString"); s.regions[#s.regions+1]=x; return x end end
    if type(k)=="string" and k:match("^%u") then return function() end end
  end})
end
MakeObj=Obj
CreateFrame=function(kind, name, parent) local o=Obj("Frame"); if parent and parent.children then parent.children[#parent.children+1]=o end; o.ev={}
  o.RegisterEvent=function(s,e) s.ev[e]=true end; o.SetScript=function(s,n,fn) s[n]=fn end; return o end
hooksecurefunc=function(t,m,fn) local old=t[m]; t[m]=function(...) local r=old(...); fn(...); return r end end
C_Timer={After=function(_,fn) fn() end}
ITEM_QUALITY1_DESC="Common"; ITEM_QUALITY2_DESC="Uncommon"
SLOTS={}
GetLootSlotInfo=function(i) local s=SLOTS[i]; return s.tex, s.name, 1, nil, s.q or 1, false, s.quest, s.qid, s.active end
AetherSkins_Windows={started=true, ours={}, H={}}
-- the skinner's helpers, minimal
local H=AetherSkins_Windows.H
H.MEDIA="M\\"; H.WHITE="W"; H.NAVY={0,0,0.3}; H.FontFile=function(w) return "F"..w end
H.Tex=function(owner, layer, sub, file, c) local t=owner:CreateTexture(); t.file=file; t:SetVertexColor(c[1],c[2],c[3],c[4]); return t end
H.RoundPieces=function(owner, layer, sub, box, kind, c) local p={}; for i=1,4 do p[i]=H.Tex(owner,layer,sub,"line",c) end; return p end
-- rows like Blizzard's loot list
function Row(slot)
  local r=MakeObj("Frame"); r.slot=slot
  r.GetSlotIndex=function(s) return s.slot end
  r.Init=function(s) s.QualityText:SetText(_G["ITEM_QUALITY"..(SLOTS[s.slot].q or 1).."_DESC"]) end
  r.QualityText=r:CreateFontString()
  r.Item=MakeObj("Button"); r.Item.icon=MakeObj("Texture")
  return r
end
ROWS={}
LootFrame={ScrollBox={ForEachFrame=function(_,fn) for _,r in ipairs(ROWS) do fn(r) end end}}
''')
L.execute(open('/home/claude/brand/AetherSkins/AetherSkins_Loot.lua').read())
L.execute(r'''
EV=nil
-- the loot event frame is the last frame made by the file
SLOTS={ {name="Goretusk Liver", quest=true, qid=nil}, {name="Chunk of Boar Meat"}, {name="A Torn Letter", quest=false, qid=123, active=false} }
ROWS={Row(1),Row(2),Row(3)}
for _,r in ipairs(ROWS) do r:Init() end
AetherSkins_Windows.Loot.Refresh()
function EdgeShown(r) local m=r.children[1]; if not m then return false end
  for _,t in ipairs(m.regions) do if t.file=="line" and t.shown then return true end end return false end
function Badge(r) local m=r.children[1]; return m and m.children[1] and m.children[1].shown end
''')
ok = True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
E = L.eval
expect("quest item: blue edge", E('EdgeShown(ROWS[1])'), True)
expect("quest item: label says Quest Item", E('ROWS[1].QualityText.text'), "Quest Item")
expect("quest item: label in quest blue", E('ROWS[1].QualityText.color[3]'), 0.94)
expect("quest item: no badge (doesn't start a quest)", E('Badge(ROWS[1])'), False)
expect("ordinary item: no marks", E('ROWS[2].children[1] == nil'), True)
expect("ordinary item: label stays Common", E('ROWS[2].QualityText.text'), "Common")
expect("quest starter: edge", E('EdgeShown(ROWS[3])'), True)
expect("quest starter: badge", E('Badge(ROWS[3])'), True)
# a row reused for another item: Blizzard calls Init again -> our hook re-marks
L.execute('ROWS[1].slot=2; ROWS[1]:Init()')
expect("reused row: marks gone", E('EdgeShown(ROWS[1])'), False)
expect("reused row: Blizzard's label back", E('ROWS[1].QualityText.text'), "Common")
expect("reused row: label color back", E('ROWS[1].QualityText.color[3]'), 1)
L.execute('ROWS[2].slot=1; ROWS[2]:Init()')
expect("reused row: quest item marked again on Init", E('EdgeShown(ROWS[2]) and ROWS[2].QualityText.text'), "Quest Item")
# an item you're already on the quest for (questID, active) is a quest item without "!"
L.execute('SLOTS[3].active=true; ROWS[3]:Init()')
expect("active quest item: edge, no badge", (E('EdgeShown(ROWS[3])'), E('Badge(ROWS[3])')), (True, False))
# windows skin off: nothing
L.execute('AetherSkins_Windows.started=false; local r=Row(1); ROWS={r}; r:Init(); AetherSkins_Windows.Loot.Refresh(); OFFROW=r')
expect("skins off: no marks", E('OFFROW.children[1] == nil'), True)
print("ALL OK" if ok else "SOME FAILED")
