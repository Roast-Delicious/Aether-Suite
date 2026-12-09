# Minimap look A (user, Nov 30 17:04-17:05): navy ring with crisp gold edge
# lines at twice the resolution, gold-rimmed buttons and pills, logo C on the
# Hub's minimap button, the Hub's tabs 16 lower.
import math, re
from PIL import Image
M = '/home/claude/aether-suite/AetherHub/Media/'
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
def near(p, q, tol=40): return sum(abs(a - b) for a, b in zip(p[:3], q)) <= tol and p[3] > 240
GOLD, NAVY2 = (255, 176, 0), (24, 48, 92)
for n in ('ring_plain', 'ring_white'):   # ring_day/ring_night retired Dec 2
    im = Image.open(M + n + '.tga').convert('RGBA')
    check(im.size == (1024, 1024), n + ": 1024x1024 (twice the old 512)")
c = 512
im = Image.open(M + 'ring_plain.tga').convert('RGBA')
# Dec 1 07:08: the band is now solid gold, r 404-415 (about 4 screen px)
for ang in (0, 37, 90, 200, 300):
    t = math.radians(ang)
    at = lambda r: im.getpixel((int(c + r * math.cos(t)), int(c + r * math.sin(t))))
    check(near(at(406.5), GOLD) and near(at(409.5), GOLD) and near(at(412.5), GOLD), "ring at %d deg: solid gold band" % ang)
    check(at(398)[3] < 10 and at(422)[3] < 10, "ring at %d deg: clear inside and outside the band" % ang)
run = sum(1 for r in range(400, 440) if near(im.getpixel((c + r, c)), GOLD, 60))
check(9 <= run <= 12, "one solid gold band of ~11 texels (%d)" % run)
d = Image.open(M + 'btn_disc_gold.tga').convert('RGBA')
check(d.size == (128, 128) and near(d.getpixel((3, 64)), GOLD, 60) and near(d.getpixel((64, 64)), (19, 40, 74)), "btn_disc_gold: navy with a gold rim, 128 px")
import os
check(not os.path.exists(M + 'aether_logo_small.tga'), "aether_logo_small removed (Dec 9 cleanup: nothing loaded it)")
sk = open('/home/claude/brand/AetherSkins/AetherSkins.lua').read()
check(sk.count('btn_disc_gold') == 4 and '"btn_disc")' not in sk, "Skins: sun and tracking buttons (and their highlights) use the gold-rimmed disc")
check('Pill(zonePill, "BACKGROUND", GOLD)' in sk, "Skins: the zone pill has a gold edge")
check('icon:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1); icon:SetPoint("CENTER")' in sk, "Skins: gold magnifier")
co = open('/home/claude/brand/AetherCoords/AetherCoords.lua').read()
check('local NAVY, EDGE = { 0.075, 0.157, 0.29 }, { 1, 0.69, 0 }' in co, "Coords: the readout pill has a gold edge")
hub = open('/home/claude/brand/AetherHub/AetherHub.lua').read()
# Dec 8: Bobby replaced logo C (Hub 1.40.0); the tabs now hang under the search box (1.39.0)
check('AetherHub_MakeWisp(b, 27, true)' in hub and 'Media\\\\btn_disc_gold")' in hub, "Hub minimap button: Bobby, gold highlight")
check('tab:SetPoint("TOP", prev, "BOTTOM", 0, prev == search and -6 or -3)' in hub, "Hub tabs hang under the search box, clear of the crest")
print("ALL OK" if ok else "FAILED")
