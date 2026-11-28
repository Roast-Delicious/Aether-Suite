from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
local M = {}
M.__index = function(t,k) return M[k] or (type(k)=="string" and k:match("^%u") and function() end or nil) end
function New(name) local f=setmetatable({name=name, shown=true, regions={}, pts={}, scripts={}, w=0,h=0}, M); if name then _G[name]=f end; return f end
function M.GetName(s) return s.name end
function M.IsForbidden() return false end
function M.Hide(s) s.shown=false end
function M.Show(s) s.shown=true end
function M.IsShown(s) return s.shown end
function M.SetShown(s,v) s.shown=v and true or false end
function M.GetEffectiveScale() return 1 end
function M.CreateTexture(s) local t=New(); t.tex=true; s.regions[#s.regions+1]=t; return t end
function M.IsObjectType(s,t) return t=="Texture" and s.tex end
function M.GetRegions(s) return unpack(s.regions) end
function M.SetColorTexture(s,r,g,b,a) s.color={r,g,b,a} end
function M.ClearAllPoints(s) s.pts={} end
function M.SetPoint(s,p,rel,rp,x,y) s.pts[#s.pts+1]={p,rel,rp,x,y}; if p=="BOTTOMLEFT" and rel==UIParent then s.l=x; s.b=y end end
function M.SetSize(s,w,h) s.w=w; s.h=h end
function M.SetHeight(s,h) s.h=h end
function M.GetLeft(s) return s.l end
function M.GetBottom(s) return s.b end
function M.GetRight(s) return s.l and s.l+s.w end
function M.GetTop(s) return s.b and s.b+s.h end
function M.IsMouseOver() return false end
function M.HasFocus() return false end
function M.GetFont() return "Fonts\\ARIALN.TTF", 14, "" end
function M.SetScript(s,k,f) s.scripts[k]=f end
function M.RegisterEvent() end
hooksecurefunc=function(a,b,c) if type(a)=="string" then local o=_G[a]; _G[a]=function(...) local r=o(...); b(...); return r end else local o=a[b]; a[b]=function(...) local r=o(...); c(...); return r end end end
CreateFrame=function(_,name) local f=New(name); FR=FR or {}; FR[#FR+1]=f; return f end
unpack=table.unpack
UIParent=New("UIParent")
C_Timer={After=function(_,fn) fn() end}
NUM_CHAT_WINDOWS=2
CHAT_FRAME_TEXTURES={"Background","TopLeftTexture"}
for i=1,2 do local cf=New("ChatFrame"..i); cf.l=20; cf.b=200; cf.w=400; cf.h=150
  New("ChatFrame"..i.."Background"); New("ChatFrame"..i.."TopLeftTexture"); New("ChatFrame"..i.."ButtonFrame")
  local tab=New("ChatFrame"..i.."Tab"); tab:CreateTexture(); tab.l=20; tab.b=350; tab.w=60; tab.h=24
  New("ChatFrame"..i.."EditBox"):CreateTexture()
end
New("ChatFrameMenuButton"); New("ChatFrameChannelButton")
FONTSET={}
FCF_SetChatWindowFontSize=function(_,cf,size) FONTSET[cf.name]=size end
ChatEdit_DeactivateChat=function() end; ChatEdit_ActivateChat=function() end; FCF_Tab_OnClick=function() end
GeneralDockManager={selected=ChatFrame1}
strsplit=function(sep,s,n) local a,b=s:match("^(%S*)%s*(.*)$"); if b=="" then b=nil end; return a,b end
strlower=string.lower; strtrim=function(s) return (s:gsub("^%s+",""):gsub("%s+$","")) end
AetherMeterDB={opacityOutCombat=0.2}; SlashCmdList={}
function M.SetText(s,t) s.text=t end
function M.CreateFontString(s) return New() end
function M.GetText(s) return s.text end
UISpecialFrames={}; tinsert=table.insert
GameTooltip=New("GameTooltip")
MSGS={"|cff40c040[1. General]|r |Hplayer:Jay|h[Jay]|h: hello", "SECRET", "You receive loot: |cffffffff|Hitem:2589::::::::|h[Linen Cloth]|h|r |TInterface\\Icons\\x:0|t x2"}
issecretvalue=function(v) return v=="SECRET" end
ChatFrame1.GetNumMessages=function() return #MSGS end
ChatFrame1.GetMessageInfo=function(_,i) return MSGS[i], 1,1,1 end
ChatFrame1Tab.text="General"

function AetherBars_PanelRects() return {
  {L=383,R=868,B=270,T=332}, {L=383,R=1072,B=340,T=400}, {L=383,R=1072,B=408,T=478},
  {L=1078,R=1766,B=340,T=400}, {L=1078,R=1896,B=408,T=478} } end
''')
L.execute(open('/home/claude/brand/AetherChat/AetherChat.lua').read().replace("local ADDON = ...","local ADDON = 'AetherChat'"))
L.execute("""
for _,f in ipairs(FR) do if f.scripts.OnEvent then EV=f end end
EV.scripts.OnEvent(EV,"ADDON_LOADED","AetherChat"); EV.scripts.OnEvent(EV,"PLAYER_ENTERING_WORLD")
""")
fails=0
def expect(what, got, want):
    global fails
    ok = got == want
    if not ok: fails += 1
    print(("ok   " if ok else "FAIL ") + what + ("" if ok else "   got %r want %r" % (got, want)))
expect("copy button on by default", L.eval('AetherChatDB.copyButton'), True)
L.execute('SlashCmdList.AETHERCHAT("copy")')
w=L.eval('AetherChatCopy')
expect("copy window opens", w.shown, True)
expect("title names the tab", w.title.text, "Copy Chat: General")
expect("plain text: colors, links and icons out, secret line skipped", w.edit.text,
       "[1. General] [Jay]: hello\nYou receive loot: [Linen Cloth] x2")
expect("note counts the skipped line", "1 line couldn't be read" in w.note.text, True)
expect("Esc closes it", "AetherChatCopy" in list(L.eval('UISpecialFrames').values()), True)
L.execute('AetherChatCopy:Hide(); SlashCmdList.AETHERCHAT("copy off")')
expect("copy off saved", L.eval('AetherChatDB.copyButton'), False)
L.execute('SlashCmdList.AETHERCHAT("copy on")')
expect("copy on saved", L.eval('AetherChatDB.copyButton'), True)
expect("Hub can open it", L.eval('type(AetherChat_OpenCopy)'), "function")
print("ALL OK" if not fails else "SOME FAILED")
import sys; sys.exit(1 if fails else 0)
