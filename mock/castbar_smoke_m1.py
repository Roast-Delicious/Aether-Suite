# M1 (the mist bed) with the new zip-in opening, two cast speeds (user Dec
# 17 14:41: "M1, but the mist should use the speed of Expert Cooking for
# all animations. Do a mockup of two animations at different speeds with
# the slow mist"). The mist's billowing ran at the same rate in every
# column of castbar_smoke_zipmist.mp4, but the short casts restarted it
# from the same frame every loop, so it looked fast and jumpy; the 17 s
# cast ran it unbroken. Here it runs on its own clock (the game's time in
# the build), never restarting with a cast, so it rolls slowly the same
# way under every cast. Only its fade in and out follow the cast.
import os, sys
exec(open('/home/claude/aether-suite/mock/castbar_smoke_zipmist.py').read().split("KINDS = [('bed'")[0])
def mist_own(t, k_cast):
    """M1 with the billows on the steady clock t, faded by the cast's own time"""
    fade = 1 - min(1, max(0, k_cast - DUR) / 0.8)
    born = min(1, k_cast / 0.3)
    b, ad = billows(t, 7)
    ex = np.clip((xs - X0 + 4) / 30, 0, 1) ** 1.3 * np.clip((X0 + W0 + 6 - xs) / 30, 0, 1) ** 1.3
    hn = HN[(np.round(xs * 2 + 3 * t).astype(int)) % HN.shape[0]]
    half = (8 + 9 * hn)[None, :]
    ey = np.clip(1 - ad / half, 0, 1) ** 0.6
    return np.clip(b * ex[None, :] * ey * 1.2, 0, 1) * 0.6 * fade * born
CASTS = [('Aimed Shot', '1.5 s cast', 1.5, (1.00, 0.69, 0.00)), ('Frostbolt', '3 s cast', 3.0, (0.50, 1.00, 1.00))]
def compose(t):
    global DUR
    rows = []
    for name, lab, dur, col in CASTS:
        tt = t % (dur + GAP)
        L, a, p = layers(np.array(col), tt, dur)
        keep = DUR; DUR = dur
        try: m = mist_own(t, tt)
        finally: DUR = keep
        rows.append(tile(comp(L, a, m), name, lab))
    return np.vstack(rows)
DUR = 3.0
if os.environ.get('STILL'):
    _I.fromarray(np.vstack([compose(t) for t in (0.4, 1.2, 2.6)])).save(OUT + 'castbar_smoke_m1.png'); sys.exit()
render(OUT + 'castbar_smoke_m1.mp4', [i / 30 for i in range(30 * 12)], zoom=True)
print('ok')
