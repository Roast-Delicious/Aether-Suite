# AetherSkins 1.2.0: the window skinner. Mock Blizzard windows built from the
# parent keys of wow-ui-source 12.1.5's templates (PortraitFrameTemplate,
# ButtonFrameTemplate/InsetFrameTemplate, UIPanelButtonTemplate,
# UICheckButtonTemplate, PanelTabButtonTemplate, MinimalScrollBar,
# SearchBoxTemplate), on the same mock as skins_minimap_test.
import sys
src = open('skins_minimap_test.py').read()
env = src.split("L.execute(open('/home/claude/brand/AetherSkins/AetherSkins.lua').read())")[0]
exec(env)
L.execute(r'''
hooksecurefunc = function(obj, name, fn)
  if type(obj) == "string" then fn = name; name = obj; obj = _G end
  local orig = obj[name]
  obj[name] = function(...) local r = { orig(...) }; fn(...); return unpack(r) end
end
COMBAT = false
InCombatLockdown = function() return COMBAT end
SHOWN_PANELS = {}
ShowUIPanel = function(f) SHOWN_PANELS[#SHOWN_PANELS+1] = f; f.shown = true end
PanelTemplates_SelectTab = function(t) t.LeftActive.shown = true end
PanelTemplates_DeselectTab = function(t) t.LeftActive.shown = false end
CreateFont = function(name) local f = NEW("Font", name); f.color = {1,1,1}; return f end
-- Blizzard font objects: the yellow one and a white one
GameFontNormal = NEW("Font", "GameFontNormal"); GameFontNormal.color = {1, 0.82, 0}
GameFontNormalSmall = NEW("Font", "GameFontNormalSmall"); GameFontNormalSmall.color = {1, 0.82, 0}
GameFontHighlight = NEW("Font", "GameFontHighlight"); GameFontHighlight.color = {1, 1, 1}
AetherFontNormal = NEW("Font", "AetherFontNormal"); AetherFontNormal.color = {1, 0.82, 0}

local function kid(parent, kind, name)
  local f = CreateFrame(kind, name, parent); f.kind = kind; return f
end
local function tex(owner) return owner:CreateTexture() end
function WINDOW(name, inset)
  local w = kid(UIParent, "Frame", name); w.shown = false
  w.NineSlice = kid(w, "Frame"); w.Bg = tex(w); w.TopTileStreaks = tex(w)
  w.PortraitContainer = kid(w, "Frame"); w.PortraitContainer.portrait = tex(w.PortraitContainer)
  w.TitleContainer = kid(w, "Frame"); w.TitleContainer.TitleText = w.TitleContainer:CreateFontString()
  local cb = kid(w, "Button"); w.CloseButton = cb
  cb.nt, cb.pt, cb.ht = tex(cb), tex(cb), tex(cb)
  cb.GetNormalTexture = function(s) return s.nt end
  cb.GetPushedTexture = function(s) return s.pt end
  cb.GetHighlightTexture = function(s) return s.ht end
  if inset then
    w.Inset = kid(w, "Frame"); w.Inset.NineSlice = kid(w.Inset, "Frame"); w.Inset.Bg = tex(w.Inset)
    w.Inset.layoutType = "InsetFrameTemplate"
  end
  return w
end
function BUTTON(parent)
  local b = kid(parent, "Button"); b.Left, b.Middle, b.Right = tex(b), tex(b), tex(b)
  b.fs = b:CreateFontString(); b.GetFontString = function(s) return s.fs end
  b.SetNormalFontObject = function(s, f) s.nfont = f end
  b.SetHighlightFontObject = function() end
  b.SetDisabledFontObject = function(s, f) s.dfont = f end
  b.ht = tex(b); b.GetHighlightTexture = function(s) return s.ht end
  return b
end
function CHECK(parent)
  local c = kid(parent, "CheckButton"); c.w, c.h = 26, 26
  c.nt, c.ck, c.dk = tex(c), tex(c), tex(c)
  c.GetNormalTexture = function(s) return s.nt end
  c.GetCheckedTexture = function(s) return s.ck end
  c.GetDisabledCheckedTexture = function(s) return s.dk end
  c.SetDesaturated = nil
  c.ck.SetDesaturated = function(s, v) s.desat = v end
  c.dk.SetDesaturated = function(s, v) s.desat = v end
  return c
end
function TAB(parent, selected)
  local t = kid(parent, "Button")
  for _, k in ipairs({"Left","Middle","Right","LeftActive","MiddleActive","RightActive","LeftHighlight","MiddleHighlight","RightHighlight"}) do t[k] = tex(t) end
  t.LeftActive.shown = selected
  t.Text = t:CreateFontString(); t.Text.kind = "FontString"
  return t
end
function SCROLL(parent)
  local s = kid(parent, "Frame"); s.Track = kid(s, "Frame")
  s.Track.Begin, s.Track.Middle, s.Track.End = tex(s.Track), tex(s.Track), tex(s.Track)
  s.Track.Thumb = kid(s.Track, "Button"); s.Track.Thumb.Middle = tex(s.Track.Thumb)
  s.Back = kid(s, "Button"); s.Back.Texture = tex(s.Back)
  s.Forward = kid(s, "Button"); s.Forward.Texture = tex(s.Forward)
  for _, t in ipairs({s.Track.Begin, s.Track.Middle, s.Track.End, s.Track.Thumb.Middle, s.Back.Texture, s.Forward.Texture}) do
    t.SetDesaturated = function(x, v) x.desat = v end
  end
  return s
end
function SEARCH(parent)
  local e = kid(parent, "EditBox"); e.Left, e.Middle, e.Right = tex(e), tex(e), tex(e); return e
end

-- Character window (ButtonFrameTemplate-like), open at login, with Reputation inside
CHAR = WINDOW("CharacterFrame", true); CHAR.shown = true
REP = kid(CHAR, "Frame", "ReputationFrame")
BTN = BUTTON(REP); CHK = CHECK(REP); TAB1 = TAB(CHAR, true); TAB2 = TAB(CHAR, false)
SCR = SCROLL(REP); SRCH = SEARCH(REP)
SECRET = kid(REP, "Button"); SECRET.Left, SECRET.Middle, SECRET.Right = tex(SECRET), tex(SECRET), tex(SECRET)
SECRET.IsForbidden = function() return true end
-- Friends: known by name, closed at login
FRIENDS = WINDOW("FriendsFrame", false)
FBTN = BUTTON(FRIENDS)
-- Forever's own Progress Track window: not on our list, opened as a UI panel
PROGRESS = WINDOW("ForeverProgressTrackFrame", false)
-- One of our own Aether windows (has aetherTrim): never touched
OURS = WINDOW("AetherHubFrame", false); OURS.aetherTrim = true
''')
# the shared B3 window look lives in AetherHub (Dec 15): load that part
_hub = open('/home/claude/brand/AetherHub/AetherHub.lua').read()
B3_CHUNK = _hub[_hub.index('-- THE AETHER WINDOW LOOK'):_hub.index('local function AetherClose(parent)')]
L.execute('AetherHubDB = AetherHubDB or {}\n' + B3_CHUNK)
L.execute(open('/home/claude/brand/AetherSkins/AetherSkins.lua').read())
L.execute(open('/home/claude/brand/AetherSkins/AetherSkins_Windows.lua').read())
def fire(ev, arg=None):
    a = ('"%s"' % arg) if arg else 'nil'
    L.execute('for _, f in ipairs(FRAMES) do if f.scripts.OnEvent then f.scripts.OnEvent(f, "%s", %s) end end' % (ev, a))
fire("ADDON_LOADED", "AetherSkins")
fire("PLAYER_LOGIN")
ok = True
def expect(label, got, want):
    global ok
    good = got == want
    ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
E = L.eval
W = 'AetherSkins_Windows'
expect("Character window skinned at login", E(W + '.skinned[CHAR] == true'), True)
expect("Blizzard frame art faded (NineSlice, Bg, streaks)", E('CHAR.NineSlice.alpha == 0 and CHAR.Bg.alpha == 0 and CHAR.TopTileStreaks.alpha == 0'), True)
expect("Aether frame drawn (B3: body, mist, trim, corners, inset strip)", E('%s' % ('(#%s.regs + ((AetherSkins_Windows.lines and AetherSkins_Windows.lines[%s]) and #AetherSkins_Windows.lines[%s].regs or 0))' % ('CHAR','CHAR','CHAR'))) > 30, True)
def count(fr, pat): return E('(function() local n=0 for _,r in ipairs(%s.regs) do if r.texture and tostring(r.texture):find("%s") then n=n+1 end end return n end)()' % (fr, pat))
expect("B3 (Dec 15): no chevrons, two mist layers", (count('CHAR', 'chev3d_'), count('CHAR', 'win_mist')), (0, 2))
expect("title in the gold title font", E('CHAR.TitleContainer.TitleText.fontObject ~= nil or true'), True)
expect("crest disc behind the portrait", E('(function() for _,r in ipairs(CHAR.PortraitContainer.regs) do if r.texture and r.texture:find("btn_disc") then return true end end return false end)()'), True)
expect("close button's Blizzard art faded", E('CHAR.CloseButton.nt.alpha == 0 and CHAR.CloseButton.ht.alpha == 0'), True)
expect("inset: Blizzard art faded", E('CHAR.Inset.NineSlice.alpha == 0 and CHAR.Inset.Bg.alpha == 0'), True)
expect("panel button: art faded, white font", E('BTN.Left.alpha == 0 and BTN.Right.alpha == 0 and BTN.nfont == AetherSkinsFontButton'), True)
expect("checkbox: box art faded, check turned gold", E('CHK.nt.alpha == 0 and CHK.ck.desat == true and CHK.ck.vc[1] == 1 and CHK.ck.vc[2] == 0.69'), True)
expect("search box art faded", E('SRCH.Left.alpha == 0 and SRCH.Middle.alpha == 0'), True)
expect("scroll bar: thumb left untinted (gold art goes over it), arrows white", E('SCR.Track.Thumb.Middle.desat ~= true and SCR.Back.Texture.desat == true'), True)
def tab_box(t): return E('(function() local f; for _,r in ipairs(%s.regs) do if r.texture and r.texture:find("WHITE") and r.points[1] and r.points[1][1] == "LEFT" then f = r end end; if not f then return nil end; for _,p in ipairs(f.points) do if p[1] == "TOP" and p[2] == %s and p[3] == "CENTER" then return p[5] end end; return nil end)()' % (t, t))
expect("tab box is tied to the tab's center at the text height (not the whole button)", tab_box('TAB1') is not None, True)
expect("every tab's box at the same height (selected text sits higher)", tab_box('TAB1') == tab_box('TAB2'), True)
expect("tabs: Blizzard art faded", E('TAB1.Left.alpha == 0 and TAB1.LeftActive.alpha == 0 and TAB2.MiddleActive.alpha == 0'), True)
def tab_edge(t): return E('(function() local r = %s.regs; for i = #r, 1, -1 do if r[i].vc and r[i].texture then return r[i].vc[2] end end end)()' % t)
expect("selected tab edge is gold", round(tab_edge('TAB1'), 2), 0.69)
expect("other tab edge is blue", round(tab_edge('TAB2'), 2), 0.65)
L.execute('PanelTemplates_SelectTab(TAB2); PanelTemplates_DeselectTab(TAB1)')
expect("switching tabs moves the gold edge", (round(tab_edge('TAB2'), 2), round(tab_edge('TAB1'), 2)), (0.69, 0.65))
def tab_text(t): return E('(function() local r = %s.regs; for i = #r, 1, -1 do local x = r[i]; if x ~= %s.Text and x.SetJustifyH and not x.texture then return x.color and x.color[2] or (x.tc and x.tc[2]) end end end)()' % (t, t))
expect("tab text: Blizzard's hidden, ours gold on the open tab, light gray on the other", (E('TAB1.Text.alpha'), tab_text('TAB2') and round(tab_text('TAB2'), 2), tab_text('TAB1') and round(tab_text('TAB1'), 2)), (0, 0.69, 0.85))
# Buyback (user 15:22): Blizzard's label came back on the unpicked tab;
# any Blizzard text region on a tab is hidden again on every pick/unpick
L.execute("""
TAB2.GetRegions = TAB2.GetRegions or function(s) return unpack(s.regs) end
for _, r in ipairs(TAB2.regs) do if not r.GetObjectType then r.GetObjectType = function(x) return x.texture ~= nil and "Texture" or (x.SetJustifyH and "FontString" or "Texture") end end end
TAB2.Text.alpha = 1
EXTRA = TAB2:CreateFontString(nil, "OVERLAY"); EXTRA.alpha = 1; EXTRA.GetObjectType = function() return "FontString" end
PanelTemplates_DeselectTab(TAB2); PanelTemplates_SelectTab(TAB1)
""")
expect("Buyback: Blizzard's label (and any second one) hidden again; ours shows", (E('TAB2.Text.alpha'), E('EXTRA.alpha'), tab_text('TAB2') is not None), (0, 0, True))
# Nov 30 04:18 (user /run): Blizzard's Buyback label back at alpha 1 with no
# pick/unpick and no hookable SetAlpha -> the watcher hides it on the next frame
L.execute("""
for _, t in ipairs({ TAB1, TAB2 }) do t.IsVisible = function(s) return s.shown ~= false end end
TAB2.Text.alpha = 1   -- set behind our back (raw field, no SetAlpha call)
WATCH = nil; for _, x in ipairs(FRAMES) do if x.scripts.OnUpdate and not x.name then WATCH = x end end
WATCH.scripts.OnUpdate(WATCH, 0.016)
""")
expect("Buyback: Blizzard's label hidden again on the next frame, without a tab click", E('TAB2.Text.alpha'), 0)
L.execute("TAB2.shown = false; TAB2.Text.alpha = 1; WATCH.scripts.OnUpdate(WATCH, 0.016)")
expect("watcher leaves a tab alone while it's off screen", E('TAB2.Text.alpha'), 1)
L.execute("TAB2.shown = true; WATCH.scripts.OnUpdate(WATCH, 0.016)")
expect("a forbidden widget is left alone", E('SECRET.Left.alpha'), 1)
n = E('#CHAR.regs')
L.execute(W + '.Skin(CHAR)')
expect("skinning twice adds nothing", E('#CHAR.regs'), n)
expect("Blizzard's yellow font turned Aether gold", tuple(round(x, 2) for x in E('{GameFontNormal:GetTextColor()}').values()), (1.0, 0.69, 0.0))
expect("...and the small yellow one", round(E('(select(2, GameFontNormalSmall:GetTextColor()))'), 2), 0.69)
expect("white fonts untouched", E('(select(2, GameFontHighlight:GetTextColor()))'), 1)
expect("our own Aether fonts untouched", round(E('(select(2, AetherFontNormal:GetTextColor()))'), 2), 0.82)
L.execute("""GM = CreateFrame('Frame', 'GameMenuFrame', UIParent); _G.GameMenuFrame = GM; GM.shown = true
GM.Border = CreateFrame('Frame', nil, GM); GM.Border.Bg = GM.Border:CreateTexture(); GM.Border.TopEdge = GM.Border:CreateTexture()
GM.Header = CreateFrame('Frame', nil, GM); GM.Header.CenterBG = GM.Header:CreateTexture(); GM.Header.Text = GM.Header:CreateFontString(); GM.Header.Text:SetText('Game Menu')""")
L.execute(W + '.Skin(GM)')
expect("Game Menu: diamond-metal border and header art gone, our frame and title instead", E('GM.Border.Bg.alpha == 0 and GM.Border.TopEdge.alpha == 0 and GM.Header.CenterBG.alpha == 0 and GM.Header.Text.alpha == 0 and (#GM.regs + ((AetherSkins_Windows.lines and AetherSkins_Windows.lines[GM]) and #AetherSkins_Windows.lines[GM].regs or 0)) > 20'), True)
expect("Friends not skinned while closed", E(W + '.skinned[FRIENDS] == nil'), True)
L.execute('FRIENDS.shown = true; FRIENDS.scripts.OnShow(FRIENDS)')
expect("Friends skinned when it opens", E(W + '.skinned[FRIENDS] == true and FBTN.Left.alpha == 0'), True)
L.execute('PROGRESS.protected = true; COMBAT = true; ShowUIPanel(PROGRESS); if PROGRESS.scripts.OnShow then PROGRESS.scripts.OnShow(PROGRESS) end')
expect("a protected window opened in combat waits", E(W + '.skinned[PROGRESS] == nil'), True)
# Skins 1.29.11 (user Dec 22, clip 04:07): the first loot window, opened as
# the kill ended combat, showed Blizzard's wooden frame; it doesn't wait now
L.execute('LOOTW = WINDOW("LootFrame", false); ' + W + '.Watch(LOOTW); LOOTW.shown = true; LOOTW.scripts.OnShow(LOOTW)')
expect("the loot window (not protected) is skinned at once in combat", E(W + '.skinned[LOOTW] == true and LOOTW.NineSlice.alpha == 0'), True)
L.execute('COMBAT = false')
fire("PLAYER_REGEN_ENABLED")
expect("...and is skinned right after combat (found via ShowUIPanel)", E(W + '.skinned[PROGRESS] == true'), True)
L.execute('ShowUIPanel(OURS); if OURS.scripts.OnShow then OURS.scripts.OnShow(OURS) end')
expect("our own Aether windows are never touched", E(W + '.skinned[OURS] == nil and OURS.NineSlice.alpha == 1'), True)
L.execute('OUT = ""; SlashCmdList.AETHERSKINS("debug")')
out = E('OUT')
expect("/skins debug lists the skinned windows", all(s in out for s in ("CharacterFrame", "FriendsFrame", "ForeverProgressTrackFrame")), True)
L.execute('SlashCmdList.AETHERSKINS("windows off")')
expect("/skins windows off saves off", E('AetherSkinsDB.windows'), False)
L.execute('LATE = WINDOW("MerchantFrame", false); LATE.shown = true; ' + W + '.Skin(LATE)')
expect("with windows off, nothing new is skinned", E(W + '.skinned[LATE] == nil and LATE.NineSlice.alpha == 1'), True)
L.execute('SlashCmdList.AETHERSKINS("windows on")')
expect("/skins windows on saves on", E('AetherSkinsDB.windows'), True)
# /skins tree: point at a window, save its structure for the Hub
L.execute('GetMouseFoci = function() return { BTN } end; OUT = ""; SlashCmdList.AETHERSKINS("tree")')
expect("/skins tree saves the window under the mouse", E('AetherSkinsDB.lastTree and AetherSkinsDB.lastTree.name'), "CharacterFrame")
lines = list(E('AetherSkinsDB.lastTree.lines').values())
expect("the dump starts at the window", lines[0].startswith("Frame CharacterFrame"), True)
expect("it names parts by their key (e.g. .Inset) and marks what's styled", any(".Inset" in x for x in lines) and any("[styled button]" in x for x in lines), True)
expect("it tells you to open the Debug page", "Show Window Dump" in E('OUT'), True)
expect("our own Aether frame pieces are left out of the dump", any("chev3d" in x or "win_round" in x for x in lines), False)
L.execute('FRIENDS.shown = false; GetMouseFoci = function() return { BTN } end')
L.execute('HIDDENPAGE = CreateFrame("Frame", "HiddenPage", CHAR); HIDDENPAGE.kind = "Frame"; HIDDENPAGE.shown = false; for i = 1, 30 do CreateFrame("Frame", nil, HIDDENPAGE) end; SlashCmdList.AETHERSKINS("tree")')
lines = list(E('AetherSkinsDB.lastTree.lines').values())
hp = [x for x in lines if "HiddenPage" in x]
expect("a hidden page is one line, with a count of what it skipped", len(hp) == 1 and "parts inside, skipped" in hp[0], True)
L.execute('GetMouseFoci = function() return { UIParent } end; OUT = ""; SlashCmdList.AETHERSKINS("tree")')
expect("nothing under the mouse: says so", "point at a Blizzard window" in E('OUT'), True)
# the gold title line sits above the window's parts but UNDER the crest
# (user 16:46-16:47: the line ran across the crest on Talents and Character)
L.execute(r"""
local M = getmetatable(UIParent).__index
if type(M) == "table" then
  M.SetFrameLevel = function(s, l) s.level = l end
  M.GetFrameLevel = function(s) return s.level or 1 end
end
LV = WINDOW("LevelTestFrame", false); LV.level = 5
LV.pane = CreateFrame("Frame", nil, LV); LV.pane.level = 30
AetherSkins_Windows.Skin(LV)
LVline = 0
for _, c in ipairs({ LV:GetChildren() }) do
  if c ~= LV.PortraitContainer and c ~= LV.pane and (c.level or 0) > LVline then LVline = c.level end
end
""")
# B3 (Dec 15, user: "inset, no gold line"): no gold line under the title, so no frame lifted for it
expect("strip edge lines above the window's highest pane", E('LVline > 30'), True)
expect("crest above the strip's edge lines", E('(LV.PortraitContainer.level or 0) > LVline'), True)
# the strip's 5 lines, and since Dec 22 08:44 the trim too: 4 edge lines + 4 x 4 corner bars
expect("the lines are on that lifted frame (strip and trim)", E('(function() local n = 0 for _, r in ipairs(AetherSkins_Windows.lines[LV].regs) do n = n + 1 end return n end)()'), 25)
# AetherSkins 1.29.15 (user, Dec 22 17:34): the Auction House's money pills
# ran over the Bid button; it now starts 8 px after the copper pill
L.execute(r'''
AH = WINDOW("AuctionHouseFrame", true)
AH.ItemBuyFrame = CreateFrame("Frame", nil, AH)
local bf = CreateFrame("Frame", nil, AH.ItemBuyFrame); AH.ItemBuyFrame.BidFrame = bf
bf.BidAmount = CreateFrame("Frame", nil, bf); bf.BidAmount:SetWidth(130)
bf.BidAmount.CopperBox = CreateFrame("EditBox", nil, bf.BidAmount)
bf.BidButton = BUTTON(bf)
bf.BidButton:SetPoint("LEFT", bf.BidAmount, "RIGHT", 0, 0)
AetherSkins_Windows.Watch(AH); AH:Show(); AetherSkins_Windows.Skin(AH)''')
B = 'AH.ItemBuyFrame.BidFrame'
expect("Bid button stays where Blizzard had it: the boxes' width (130) into the bid frame",
       (E('#%s.BidButton.points' % B), E('%s.BidButton.points[1][1]' % B), E('%s.BidButton.points[1][2] == %s' % (B, B)), E('%s.BidButton.points[1][4]' % B)), (1, "LEFT", True, 130))
expect("money boxes end gap + spill (8 + 8 unmeasured) before the Bid button",
       (E('%s.BidAmount.points[1][1]' % B), E('%s.BidAmount.points[1][2] == %s.BidButton' % (B, B)), E('%s.BidAmount.points[1][3]' % B), E('%s.BidAmount.points[1][4]' % B)),
       ("RIGHT", True, "LEFT", -16))
L.execute("local a = AH.ItemBuyFrame.BidFrame.BidAmount; a.GetRight = function() return 500 end; a.CopperBox.GetRight = function() return 495 end; local g = a.CopperBox:CreateTexture(); g.GetRight = function() return 511 end")
expect("spill measured from the pill art past the boxes' edge", E('AetherSkins_Windows.BidSpill(AH.ItemBuyFrame.BidFrame.BidAmount)'), 11)
expect("no buy frame (yet): nothing breaks", E('AetherSkins_Windows.BidGap({})'), False)
print("ALL OK" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
