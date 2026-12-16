# Directions to an NPC (user Dec 16 03:54: "select a POI NPC and receive
# directions to their location ... on the world map, or from some sort of a
# selection dropdown or window"). Three ways in, all handing the NPC's spot to
# AetherLedger_Travel.Start (the Ledger's directions, boats and flights too):
#   A  on the world map: click a Pathfinder NPC icon -> directions
#   B  a Find an NPC window: search by name or job, nearest first
#   C  nearest-of-a-kind in one click (minimap button menu, /pfm near)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def F(w, s): return ImageFont.truetype(FD + w + '.ttf', s)
NAVY, NAVY2, LINE, BLUE = (11, 18, 32), (17, 28, 48), (47, 111, 181), (77, 166, 255)
GOLD, SOFT, WHITE, GRAY = (255, 176, 0), (255, 214, 120), (235, 235, 235), (150, 156, 166)
GREEN = (120, 220, 120)
W, H = 1800, 1250
img = Image.new('RGB', (W, H), (8, 12, 20))
d = ImageDraw.Draw(img)
def panel(x0, y0, x1, y1, title=None):
    d.rounded_rectangle((x0, y0, x1, y1), 8, fill=NAVY, outline=LINE, width=2)
    if title:
        d.text((x0 + 16, y0 + 10), title, font=F('SemiBold', 22), fill=GOLD)
def button(x, y, w, text, h=30, size=17, red=False):
    d.rounded_rectangle((x, y, x + w, y + h), 4, fill=(18, 34, 62), outline=(220, 70, 70) if red else BLUE, width=2)
    f = F('SemiBold', size); tw = d.textlength(text, font=f)
    d.text((x + (w - tw) / 2, y + (h - size) / 2 - 2), text, font=f, fill=GOLD)
def label(x, y, text):
    d.text((x, y), text, font=F('Bold', 30), fill=GOLD, stroke_width=3, stroke_fill=(0, 0, 0))

# ---------- A: on the map ----------
label(30, 14, "A  On the map: click an NPC's icon")
m = Image.open('/home/claude/aether-suite/refs/map_window_src.png').convert('RGB')
# the zone map part, Astranaar
crop = m.crop((0, 100, 1080, 850)).resize((860, 597), Image.LANCZOS)
img.paste(crop, (30, 60))
# a stable master icon (Maluressian, Astranaar 36.5, 50.4) under the cursor
ix, iy = 30 + 404, 60 + 293
d.ellipse((ix - 15, iy - 15, ix + 15, iy + 15), fill=(20, 30, 50), outline=(110, 200, 120), width=3)
d.text((ix - 7, iy - 13), "S", font=F('Bold', 20), fill=(180, 240, 180))
# arrow cursor
cur = [(ix + 6, iy + 4), (ix + 6, iy + 30), (ix + 13, iy + 23), (ix + 19, iy + 35), (ix + 23, iy + 33), (ix + 17, iy + 21), (ix + 27, iy + 21)]
d.polygon(cur, fill=(240, 240, 240), outline=(0, 0, 0))
# tooltip
tx, ty = ix + 36, iy - 62
d.rounded_rectangle((tx, ty, tx + 418, ty + 172), 6, fill=(10, 16, 30), outline=LINE, width=2)
d.text((tx + 14, ty + 10), "Maluressian", font=F('SemiBold', 22), fill=WHITE)
d.text((tx + 14, ty + 38), "Stable Master", font=F('Regular', 18), fill=GRAY)
d.text((tx + 14, ty + 62), "Astranaar, Ashenvale  36.5, 50.4", font=F('Regular', 17), fill=GRAY)
d.line((tx + 14, ty + 92, tx + 404, ty + 92), fill=(40, 60, 95), width=1)
d.text((tx + 14, ty + 98), "Click: directions here", font=F('SemiBold', 18), fill=GREEN)
d.text((tx + 14, ty + 122), "Right-click: add a waypoint", font=F('Regular', 17), fill=(120, 190, 255))
# a pile: click lists everyone
px, py = 30 + 320, 60 + 244
d.text((px + 210, py + 228), "A pile? Click it for a list,", font=F('SemiBold', 17), fill=WHITE, stroke_width=2, stroke_fill=(0, 0, 0))
d.text((px + 210, py + 250), "then pick who to go to.", font=F('SemiBold', 17), fill=WHITE, stroke_width=2, stroke_fill=(0, 0, 0))

# ---------- the directions it starts (shared by A, B and C) ----------
panel(30, 680, 890, 860, "The directions you already know (from the Ledger)")
d.text((50, 722), "To Maluressian (Stable Master), Astranaar", font=F('SemiBold', 19), fill=WHITE)
for i, (step, t) in enumerate([("1.  Fly from Rut'theran Village to Auberdine", "~3 min"),
                                ("2.  Boat... no: fly Auberdine to Astranaar (known)", "~4 min"),
                                ("3.  Walk to the stable, east of the inn", "~1 min")]):
    d.text((60, 752 + i * 30), step.replace("Boat... no: fly", "Fly"), font=F('Regular', 18), fill=(210, 215, 225))
    d.text((800, 752 + i * 30), t, font=F('Regular', 18), fill=GRAY)
d.text((50, 840 - 8), "Same window, same star on your map, same re-planning when you stray.", font=F('Regular', 15), fill=GRAY)

# ---------- B: Find an NPC window ----------
label(930, 14, "B  A Find an NPC window")
bx, by, bw, bh = 930, 60, 840, 800
panel(bx, by, bx + bw, by + bh)
d.text((bx + 18, by + 12), "Find an NPC", font=F('SemiBold', 24), fill=GOLD)
d.text((bx + 175, by + 18), "nearest first, from where you stand", font=F('Regular', 16), fill=GRAY)
d.text((bx + bw - 34, by + 10), "x", font=F('Bold', 24), fill=GOLD)
# search box
d.rounded_rectangle((bx + 18, by + 54, bx + bw - 18, by + 92), 5, fill=(6, 10, 20), outline=BLUE, width=2)
d.text((bx + 30, by + 61), "stable", font=F('Regular', 20), fill=WHITE)
d.line((bx + 92, by + 62, bx + 92, by + 86), fill=WHITE, width=2)
d.text((bx + 360, by + 63), "name or job: \"stable\", \"Jen'shan\", \"arrows\"", font=F('Regular', 15), fill=(110, 116, 128))
# chips
chips = ["Your trainers", "Stable master", "Flight master", "Innkeeper", "Mailbox", "Repair", "Bank", "Auction house", "Ammo", "More..."]
cx, cy = bx + 18, by + 106
for c in chips:
    f = F('SemiBold', 16); tw = d.textlength(c, font=f) + 24
    if cx + tw > bx + bw - 18: cx, cy = bx + 18, cy + 36
    on = (c == "Stable master")
    d.rounded_rectangle((cx, cy, cx + tw, cy + 28), 14, fill=(60, 44, 8) if on else (18, 34, 62), outline=GOLD if on else BLUE, width=2)
    d.text((cx + 12, cy + 4), c, font=f, fill=(255, 226, 150) if on else GOLD)
    cx += tw + 8
# results
rows = [("Seriadne", "Stable Master", "Dolanaar, Teldrassil", "Walk ~1 min", True),
        ("Alassin", "Stable Master", "Darnassus (Cenarion Enclave)", "Walk ~4 min", True),
        ("Maluressian", "Stable Master", "Astranaar, Ashenvale", "Flights ~8 min", True),
        ("Kenyth? (you talked to them)", "Stable Master", "Auberdine, Darkshore", "Flight ~5 min", False)]
y = cy + 54
d.text((bx + 18, y - 16), "4 found", font=F('Regular', 15), fill=GRAY)
for i, (n, job, where, trip, known) in enumerate(rows):
    if i == 3: n = "Caylais Moonfeather's neighbor"  # placeholder replaced below
    yy = y + 8 + i * 92
    d.rounded_rectangle((bx + 18, yy, bx + bw - 18, yy + 82), 6, fill=NAVY2 if i else (24, 40, 70), outline=(40, 70, 115), width=1)
    d.ellipse((bx + 32, yy + 20, bx + 72, yy + 60), fill=(20, 30, 50), outline=(110, 200, 120), width=3)
    d.text((bx + 45, yy + 26), "S", font=F('Bold', 22), fill=(180, 240, 180))
    d.text((bx + 88, yy + 10), n, font=F('SemiBold', 20), fill=WHITE)
    d.text((bx + 88, yy + 36), job + "  ·  " + where, font=F('Regular', 17), fill=GRAY)
    d.text((bx + 88, yy + 58), trip, font=F('Regular', 16), fill=GREEN if i < 2 else SOFT)
    button(bx + bw - 160, yy + 14, 126, "Directions")
    d.text((bx + bw - 150, yy + 52), "Show on map", font=F('Regular', 15), fill=(120, 190, 255))
# fix the 4th row: a learned NPC
d.rectangle((bx + 86, y + 8 + 3 * 92 + 8, bx + bw - 180, y + 8 + 3 * 92 + 34), fill=NAVY2)
d.text((bx + 88, y + 8 + 3 * 92 + 10), "Jaelysia", font=F('SemiBold', 20), fill=WHITE)
d.text((bx + 180, y + 8 + 3 * 92 + 14), "also on your map as an icon", font=F('Regular', 14), fill=(120, 190, 255))
d.text((bx + 18, by + bh - 66), "Opens from: the NPCs button on the world map, the Hub,", font=F('Regular', 16), fill=GRAY)
d.text((bx + 18, by + bh - 44), "the minimap button's right-click menu, or /pfm find stable", font=F('Regular', 16), fill=GRAY)

# ---------- C: nearest, one click ----------
label(30, 880, "C  The nearest one, in one click")
panel(30, 925, 890, 1230)
# minimap button menu
mx, my = 60, 950
d.rounded_rectangle((mx, my, mx + 380, my + 260), 6, fill=(10, 16, 30), outline=LINE, width=2)
d.text((mx + 14, my + 10), "Aether", font=F('SemiBold', 20), fill=GOLD)
d.text((mx + 14, my + 40), "Directions to the nearest...", font=F('Regular', 16), fill=GRAY)
for i, t in enumerate(["Flight master", "Innkeeper", "Mailbox", "Repair", "Hunter trainer", "Stable master"]):
    yy = my + 68 + i * 30
    d.text((mx + 26, yy), t, font=F('Regular', 19), fill=WHITE if i != 2 else SOFT)
    if i == 2:
        d.rounded_rectangle((mx + 8, yy - 3, mx + 372, yy + 25), 4, outline=GOLD, width=1)
d.text((mx + 410, my + 20), "Right-click the Aether minimap", font=F('Regular', 18), fill=WHITE)
d.text((mx + 410, my + 44), "button: the everyday services,", font=F('Regular', 18), fill=WHITE)
d.text((mx + 410, my + 68), "straight to directions.", font=F('Regular', 18), fill=WHITE)
d.text((mx + 410, my + 120), "Or type:", font=F('Regular', 18), fill=GRAY)
d.text((mx + 410, my + 146), "/pfm near mailbox", font=F('SemiBold', 20), fill=GOLD)
d.text((mx + 410, my + 176), "/pfm near flight", font=F('SemiBold', 20), fill=GOLD)
d.text((mx + 410, my + 206), "(handy in a macro)", font=F('Regular', 16), fill=GRAY)

# ---------- notes ----------
panel(930, 880, 1770, 1230, "Who you can find")
notes = ["Everyone Pathfinder knows: about 1,550 service NPCs",
         "(trainers, vendors, flight masters, innkeepers, bankers,",
         "auctioneers, stable masters...), plus every NPC you've",
         "talked to, which Pathfinder learns as you play.",
         "",
         "Your faction only. Other continents work too: the trip",
         "comes from the Ledger, boats, zeppelins and flights included.",
         "",
         "Not quest givers: the Ledger's quest directions cover those."]
for i, t in enumerate(notes):
    d.text((950, 925 + i * 30), t, font=F('Regular', 18), fill=(210, 215, 225))
img.save('/home/claude/mk/npc_directions.png')
print('ok')
