# Special-bag letter badges (user, Dec 8 16:16: "A and boogie",
# mock/bag_badges.py): a letter per special bag, the tooltip line, the marks
# switch, and a known recipe's check stepping to the bottom left.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'pack_class_test.py')).read()
exec(src[:src.index('import sys')])          # the shared Lua harness (L)
R = '/home/claude/aether-suite/'
FAIL = []
def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok: FAIL.append(what)
# bag 1: quiver (1); bag 2: herb bag (32); bag 3: enchanting bag (64); bag 5: reagent
L.execute("""CLASS='HUNTER'; Enum={BagIndex={ReagentBag=5}}
ITEMS={[0]={{1,'Linen Cloth',7,1,2589,10}}, [1]={{1,'Jagged Arrow',6,1,3030,200}},
       [2]={{1,'Peacebloom',7,1,2447,5},{2,'Formula: Enchant Bracer',9,1,6342,1}}, [3]={{1,'Strange Dust',7,1,10940,4}},
       [5]={{1,'Silk Cloth',7,1,4306,20}}}
SLOTS={[0]=16,[1]=12,[2]=10,[3]=10,[4]=0,[5]=10}
local T={[1]=1,[2]=32,[3]=64}
C_Container.GetContainerNumFreeSlots=function(b) return 0, T[b] or 0 end
CLS={} for _,list in pairs(ITEMS) do for _,it in ipairs(list) do CLS[it[5]]=it[3] end end
C_Item.GetItemInfoInstant=function(id) return id,nil,nil,nil,nil,CLS[id],0 end""")
L.execute('''local cf=CreateFrame; CreateFrame=function(...) local o=cf(...)
  local ct=o.CreateTexture; o.CreateTexture=function(s,...) local t=ct(s,...); t.SetTexture=function(x,v) x.tex=v end; return t end
  return o end''')
L.execute(open(R + 'AetherPack/AetherPack.lua').read())
L.execute('for _,f in ipairs(FR) do if rawget(f,"OnEvent") then EV=f end end; EV.OnEvent(EV,"ADDON_LOADED","AetherPack"); EV.OnEvent(EV,"PLAYER_LOGIN"); ToggleAllBags(); Fire()')
L.execute('AetherPack_RecipeState = AetherPack_RecipeState')
def btn(bag, slot): return 'AetherPackItem%d_%d' % (bag + 1, slot)
def badge(bag, slot):
    return L.eval('(function() local b=_G["%s"]; local r=b and rawget(b,"aetherR"); if not (r and r.shown) then return "none" end return tostring(r.tex.tex) end)()' % btn(bag, slot))
def layout(): L.execute('AetherPack_Layout(); Fire()')
layout()
check(badge(0, 1) == 'none', 'backpack item: no badge (' + badge(0, 1) + ')')
for bag, slot, tex in ((1, 1, 'pack_badge_a'), (2, 1, 'pack_badge_h'), (3, 1, 'pack_badge_e'), (5, 1, 'pack_rbadge')):
    got = badge(bag, slot)
    check(got.endswith(tex), 'bag %d: %s (%s)' % (bag, tex, got))
    check(os.path.exists(R + 'AetherHub/Media/' + tex + '.tga'), tex + '.tga exists')
# tooltip lines
lines = L.eval('(function() local t=AetherPack_MarkLines(_G["%s"]) or {}; return table.concat(t, " | ") end)()' % btn(2, 1))
check('H:|r in your herb bag' in lines, 'tooltip: herb line (' + lines + ')')
lines = L.eval('(function() local t=AetherPack_MarkLines(_G["%s"]) or {}; return table.concat(t, " | ") end)()' % btn(5, 1))
check('R:|r in your reagent bag' in lines, 'tooltip: reagent line still reads the same')
# marks off: the letters go
L.execute('SlashCmdList.AETHERPACK("marks off")'); layout()
check(badge(1, 1) == 'none' and badge(5, 1) == 'none', 'marks off: no letters')
lines = L.eval('(function() local t=AetherPack_MarkLines(_G["%s"]) or {}; return table.concat(t, " | ") end)()' % btn(2, 1))
check('herb' not in lines, 'marks off: no tooltip letter line')
L.execute('SlashCmdList.AETHERPACK("marks on")'); layout()
check(badge(1, 1).endswith('pack_badge_a'), 'marks on: letters back')
# Hub and docs
hub = open(R + 'AetherHub/AetherHub_Pages.lua').read()
check("special-bag items" in hub and 'pack_badge_s' in hub, 'Hub switch names the letters; Legend shows them')
print('\n%d failed' % len(FAIL) if FAIL else '\nall ok')
sys.exit(1 if FAIL else 0)
