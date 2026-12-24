# The nine class colors as storm clouds (user, Dec 24 07:00), next to today's
# glow. Same cutout and clouds as portrait_clouds.py; Sauce stands in for all.
# python3 portrait_clouds_classes.py <dir with a*.png b*.png> <out.png>
import sys, os; out = sys.argv[2]; sys.argv[2] = '/tmp/pcc'
src = open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'portrait_clouds.py')).read(); exec(src.split("FL = [")[0])
CL = [("Warrior", (.78, .61, .43)), ("Paladin", (.96, .55, .73)), ("Hunter", (.67, .83, .45)), ("Rogue", (1, .96, .41)), ("Priest", (1, 1, 1)),
      ("Shaman", (0, .44, .87)), ("Mage", (.25, .78, .92)), ("Warlock", (.53, .53, .93)), ("Druid", (1, .49, .04))]
LIFT = dict(Shaman=1.6, Warrior=1.35)        # the dark colors turn muddy as clouds: brighter
def glow(c):
    v = np.array(c[::-1], np.float32) * 255; k = np.clip(rr, 0, 1)[..., None] ** 2.4; return v * (1 - k) + v * .35 * k
S = np.full((560, 1290, 3), (24, 20, 16), np.uint8)
text(S, "Today", 20, 34); text(S, "Storm clouds", 20, 224); text(S, "Actual size", 20, 446)
for i, (n, c) in enumerate(CL):
    x = 20 + i * 140; g, b = glow(c), np.clip(clouds(c, 2 + i * 3) * LIFT.get(n, 1), 0, 255)
    for y, back in ((48, g), (238, b)): put(S, cv2.resize(ME.over(100, back, 3), (130, 130), interpolation=cv2.INTER_AREA), x, y)
    text(S, n, x + 2, 392, .5, 200, 1); text(S, n, x + 2, 196, .5, 200, 1); put(S, ME.over(100, b), x + 20, 462)
cv2.imwrite(out, S)
