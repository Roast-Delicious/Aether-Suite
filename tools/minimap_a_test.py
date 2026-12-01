# Minimap look A (user, Nov 30 17:04-17:05): navy ring with crisp gold edge
# lines at twice the resolution, gold-rimmed buttons and pills, logo C on the
# Hub's minimap button, the Hub's tabs 16 lower.
import math, re
from PIL import Image
M = '/home/claude/brand/AetherHub/Media/'
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
def near(p, q, tol=40): return sum(abs(a - b) for a, b in zip(p[:3], q)) <= tol and p[3] > 240
GOLD, NAVY2 = (255, 176, 0), (24, 48, 92)
for n in ('ring_plain', 'ring_day', 'ring_night'):
    im = Image.open(M + n + '.tga').convert('RGBA')
    check(im.size == (1024, 1024), n + ": 1024x1024 (twice the old 512)")
c = 512
im = Image.open(M + 'ring_plain.tga').convert('RGBA')
for ang in (0, 37, 90, 200, 300):
    t = math.radians(ang)
    at = lambda r: im.getpixel((int(c + r * math.cos(t)), int(c + r * math.sin(t))))
    check(near(at(427.5), GOLD) and near(at(406.5), GOLD) and near(at(417), NAVY2),
          "ring at %d deg: gold outer line, navy band, gold inner line" % ang)
    check(at(398)[3] < 10 and at(436)[3] < 10, "ring at %d deg: clear inside and outside the band" % ang)
# each gold line ~5.5 texels: the opaque gold run across the outer edge
run = sum(1 for r in range(400, 440) if near(im.getpixel((c + r, c)), GOLD, 60))
check(9 <= run <= 13, "two gold lines of ~5.5 texels each (%d gold texels across the band)" % run)
d = Image.open(M + 'btn_disc_gold.tga').convert('RGBA')
check(d.size == (128, 128) and near(d.getpixel((3, 64)), GOLD, 60) and near(d.getpixel((64, 64)), (19, 40, 74)), "btn_disc_gold: navy with a gold rim, 128 px")
lg = Image.open(M + 'aether_logo_small.tga').convert('RGBA')
check(lg.size == (64, 64) and near(lg.getpixel((1, 32)), GOLD, 90), "aether_logo_small: 64 px, gold rim")
golds = sum(1 for x in range(64) for y in range(64) if near(lg.getpixel((x, y)), GOLD, 60))
blues = sum(1 for x in range(64) for y in range(64) if near(lg.getpixel((x, y)), (77, 166, 255), 60))
check(golds > 500 and blues > 150, "logo C: bold gold A and a thick blue orbit (%d gold, %d blue texels)" % (golds, blues))
sk = open('/home/claude/brand/AetherSkins/AetherSkins.lua').read()
check(sk.count('btn_disc_gold') == 4 and '"btn_disc")' not in sk, "Skins: sun and tracking buttons (and their highlights) use the gold-rimmed disc")
check('Pill(zonePill, "BACKGROUND", GOLD)' in sk, "Skins: the zone pill has a gold edge")
check('icon:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1); icon:SetPoint("CENTER")' in sk, "Skins: gold magnifier")
co = open('/home/claude/brand/AetherCoords/AetherCoords.lua').read()
check('local NAVY, EDGE = { 0.075, 0.157, 0.29 }, { 1, 0.69, 0 }' in co, "Coords: the readout pill has a gold edge")
hub = open('/home/claude/brand/AetherHub/AetherHub.lua').read()
check('Media\\\\aether_logo_small")' in hub and 'Media\\\\btn_disc_gold")' in hub, "Hub minimap button: logo C, gold highlight")
check('tab:SetPoint("TOPLEFT", side, "TOPLEFT", 6, -7 - 16)' in hub, "Hub tabs start 16 lower, clear of the crest")
print("ALL OK" if ok else "FAILED")
