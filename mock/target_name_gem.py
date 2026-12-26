# The user's own version (Dec 26 04:26): "have the gem indicate the mob
# disposition instead and have the names use the purp, blue, oran scheme".
# python3 target_name_gem.py <Dec 25 19:24 screenshot> <out dir>
import sys, os
H0 = os.path.dirname(os.path.realpath(__file__)); __file__ = H0 + '/target_name_colors.py'
exec(open(__file__).read().split("rows = [(")[0].replace('5.5 * Q', '7 * Q').replace('w - 11 * Q', 'w - 12.5 * Q'))
GOLD, WHITE, GREEN, FOE = (255, 176, 0), (232, 232, 236), (70, 210, 90), (255, 62, 52); PURP = (186, 104, 255)
rows = [("Urs'anah", 'One-of-a-kind quest mob', 'hostile', RED, PURP, FOE), ('Ursera Scavenger', 'Quest mob', 'hostile', RED, C['quest'], FOE), ('Some quest mob', 'Quest mob', 'neutral', GOLD, C['quest'], GOLD),
        ('Some rare mob', 'Rare', 'hostile', RED, C['rare'], FOE), ('Some hostile mob', 'Ordinary mob', 'hostile', RED, WHITE, FOE), ('Some neutral mob', 'Ordinary mob', 'neutral', GOLD, WHITE, GOLD), ('Some friendly NPC', 'Townsfolk', 'friendly', GOLD, WHITE, GREEN)]
Z = 1.3; W, HH = int(380 * Z), int(92 * Z); LX = 262; im = Image.new('RGB', (LX + 2 * (W + 18) + 380 + 20, 92 + len(rows) * (HH + 12) + 170), (22, 25, 31)); d = ImageDraw.Draw(im); X = [LX, LX + W + 18, LX + 2 * (W + 18)]
for x, h, s in zip(X, ('Now', 'Your idea', 'Your idea, actual size'), ('the name: hostile, or not', 'the name: why it matters.  The gem: how it feels about you', '')): d.text((x, 14), h, font=F(27, 'Medium'), fill=GOLD); d.text((x, 50), s, font=F(19), fill=(200, 204, 212))
for r, (n, t, m, now, col, gem) in enumerate(rows):
    y = 86 + r * (HH + 12); d.text((22, y + 34), t, font=F(19, 'Medium'), fill=(255, 255, 255)); d.text((22, y + 60), m, font=F(19), fill=(200, 204, 212)); cut = lambda v: v.crop((0, 12, 380, 104))
    a, b = cut(frame(n, now)), cut(frame(n, col, gem)); im.paste(a.resize((W, HH), Image.LANCZOS), (X[0], y)); im.paste(b.resize((W, HH), Image.LANCZOS), (X[1], y)); im.paste(b, (X[2], y + 14))
y = 86 + len(rows) * (HH + 12) + 8; d.text((22, y + 34), 'Purple', font=F(19, 'Medium'), fill=(255, 255, 255))
for x, c, s in ((X[0], C['named'], 'the purple over its head'), (X[1], PURP, 'a bit lighter, easier to read here')): im.paste(frame("Urs'anah", c, FOE).crop((0, 12, 380, 104)).resize((W, HH), Image.LANCZOS), (x, y)); d.text((x, y + HH + 6), s, font=F(19), fill=(200, 204, 212))
im.save(sys.argv[2] + '/target_name_gem.png')
