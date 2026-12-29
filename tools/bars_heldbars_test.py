# The pet bar hides during a flight: AetherChat and AetherMeter keep their
# size (the block still counts its last spot), with no panel drawn for it.
# Forgotten when you change the layout yourself (Edit Mode, Align).
import sys
src = open('/home/claude/tools/bars_trim_test.py').read()
harness = src[:src.index("LayoutTrims(); UpdateFade()")]
extra = r"""
pet = {prefix="PetActionButton"}
for i=1,10 do local x=New("CheckButton"); x.l=100+(i-1)*38; x.b=104; pet[i]=x end
groups[3]=pet
function TOP() local t=-1e9 for _,r in ipairs(AetherBars_PanelRects()) do t=math.max(t,r.T) end return t end
LayoutTrims(); A = TOP()
for i=1,10 do pet[i].shown=false end
LayoutTrims(); B = TOP()
ForgetHeldBars(); LayoutTrims(); C = TOP()
for i=1,10 do pet[i].shown=true end
LayoutTrims(); D = TOP()
for i=1,10 do pet[i].shown=false end
LayoutTrims(); E = TOP()
-- Mousse (Dec 29): the spot is already lost, no pet, but Align saved one
PetActionBar = New("Frame"); PetActionBar.l, PetActionBar.b = 100, 104
db.heldBars = {}; LayoutTrims(); GONE = TOP()
db.align = { PetActionBar = { 100, 104 } }; LayoutTrims(); G = TOP()
LayoutTrims(); G2 = db.heldBars.PetActionButton and db.heldBars.PetActionButton[4]; db.align = nil
NP=0 for k=1,9 do if trims[k] and trims[k].shown then NP=NP+1 end end
"""
code = harness + "''' + " + repr(extra) + ")\n"
ns = {}
exec(code, ns)
L = ns['L']
a, b, c, d, e = [L.eval(x) for x in "ABCDE"]
bad = 0
def chk(name, cond):
    global bad
    print(("PASS " if cond else "FAIL ") + name)
    bad += 0 if cond else 1
chk("block includes the pet bar while it shows", a > 110)
chk("hidden pet bar still counts for chat and the meter", b == a)
chk("forgotten after a layout change", c < a)
chk("learned again when it shows", d == a)
chk("held again after it hides", e == a)
chk("no panel drawn for the hidden pet bar", L.eval("NP") == 3)   # bar 1, bar 2, bags + micro menu
chk("the spot is lost and nothing's saved: two rows", L.eval("GONE") < a)
chk("lost, but Align knows where it goes: full height again, by itself", abs(L.eval("G") - (104 + 30 + 4)) < 1 and L.eval("G2") is not None)
code = open('/home/claude/brand/AetherBars/AetherBars.lua').read()
chk("opening Edit Mode and moving nothing keeps it", "if dragged or not next(db.align or {}) then ForgetHeldBars() end" in code)
sys.exit(bad)
