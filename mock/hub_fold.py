# Hub fold mockups (Nov 30 16:31): fewer visible controls per tab.
# Before = today's Action Bar Area. A-D = four ways to fold the extras.
# A also shown on Quests & Mobs and Help & Debug.
# Run from mock/: python3 hub_fold.py
import sys
from PIL import Image
import hub_layout as L
import skins_lib as K
from skins_lib import GOLD, BLUE, NAVY, WHITE, U, SS
from hub_layout import T, rect, X, Y, PX, PR

DIMTXT = (150, 156, 170)

def more(self, n, open_=False, label='More options'):
    """A quiet fold link at the end of a band: blue triangle + text + count."""
    if not self.room(24): return
    y = self.y + 10
    self.c.tri(X(PX + 9), Y(y), 3.4, BLUE, 'down' if open_ else 'right')
    T(self.c, PX + 18, y, f'{label} ({n})' if not open_ else 'Fewer options', 14.5, BLUE, 'SemiBold', 'lm')
    self.y += 24
L.Page.more = more

def band_fold(self, s, addons='', folded=False, n=0):
    """Option D: a band header with a fold triangle; folded bands show a count."""
    if not self.room(26): return
    self.c.header((X(PX - 4), Y(self.y), X(PR), Y(self.y + 20)), s, minus=False)
    self.c.tri(X(PR - 10), Y(self.y + 10), 3.4, GOLD, 'right' if folded else 'down')
    right = (f'{n} settings  ' if folded else '') + addons
    if right: T(self.c, PR - 22, self.y + 10, right, 12.5, DIMTXT, 'Regular', 'rm')
    self.y += 27 if not folded else 25
L.Page.band_fold = band_fold

def topswitch(self, s, on=False):
    """Option B: one switch on the title row."""
    x = PR - 150; y = self.y - 22
    rect(self.c, x, y, x + 16, y + 16, fill=(18, 43, 82), outline=GOLD if on else BLUE, r=2)
    if on: rect(self.c, x + 4, y + 4, x + 12, y + 12, fill=GOLD, r=1)
    T(self.c, x + 22, y + 8, s, 14.5, WHITE, 'Regular', 'lm')
L.Page.topswitch = topswitch

TITLE = ('Action Bar Area', 'Your bars, chat, meter and XP bar')

# ---------- today ----------
def before(p):
    p.title(*TITLE)
    p.band('Panels', 'Bars, Chat, Meter')
    p.check('Aether panel behind your action bars')
    p.check('Aether panel behind your chat')
    p.band('Fading', 'Bars, Chat, Meter')
    p.slider('Panels in combat', 0.8, '80%')
    p.slider('Panels out of combat', 0.3, '30%')
    p.slider('Action bars when idle', 1.0, '100%')
    p.check('Bars solid in combat', ux=0, row_end=False); p.check('Bars solid under your mouse', ux=210)
    p.band('Action bars', 'AetherBars')
    p.slider('Icon edge darkness', 0.85, '85%')
    p.check('Cooldown glow (orange after use, green when ready)')
    p.check('Macro names on buttons', ux=0, row_end=False); p.check("Hide Blizzard's bar art", ux=210)
    p.choice('Match button size to Action Bar 1', ['Bar 2', 'All Bars', 'Off'], 'Bar 2')
    p.buttons(['Align Bars...', 'Undo Last Align', 'Open Edit Mode'])

# ---------- A: a "More options" link at the end of each band ----------
def opt_a(p, open_bars=False):
    p.title(*TITLE)
    p.band('Action bars', 'AetherBars')
    p.check('Aether panels behind your bars and chat')
    p.check('Cooldown glow (orange after use, green when ready)')
    p.check("Hide Blizzard's bar art", ux=0, row_end=False); p.check('Macro names on buttons', ux=210)
    p.buttons(['Align Bars...', 'Open Edit Mode'])
    if open_bars:
        p.more(0, open_=True)
        p.slider('Action bars when idle', 1.0, '100%')
        p.slider('Icon edge darkness', 0.85, '85%')
        p.choice('Match button size to Action Bar 1', ['Bar 2', 'All Bars', 'Off'], 'Bar 2')
    else:
        p.more(7)
    p.band('Chat', 'AetherChat')
    p.check('Chat fits left of your bars')
    p.check('Show a copy button while you hover the chat')
    p.more(4)
    p.band('Meter', 'AetherMeter')
    p.check('Show the meter')
    p.choice('Show', ['DPS and HPS', 'DPS only', 'HPS only'], 'DPS and HPS')
    p.more(5)
    p.band('XP bar', 'AetherBars')
    p.more(2, label='Size')

# ---------- B: one "Show all options" switch per tab ----------
def opt_b(p):
    p.title(*TITLE)
    p.topswitch('Show all options')
    p.band('Action bars', 'AetherBars')
    p.check('Aether panels behind your bars and chat')
    p.check('Cooldown glow (orange after use, green when ready)')
    p.check("Hide Blizzard's bar art", ux=0, row_end=False); p.check('Macro names on buttons', ux=210)
    p.buttons(['Align Bars...', 'Open Edit Mode'])
    p.band('Chat', 'AetherChat')
    p.check('Chat fits left of your bars')
    p.check('Show a copy button while you hover the chat')
    p.band('Meter', 'AetherMeter')
    p.check('Show the meter')
    p.choice('Show', ['DPS and HPS', 'DPS only', 'HPS only'], 'DPS and HPS')
    p.note('18 more settings on this tab. Tick Show all options to see them.')

# ---------- C: one folded "Fine-tuning" band at the end of each tab ----------
def opt_c(p):
    p.title(*TITLE)
    p.band('Action bars', 'AetherBars')
    p.check('Aether panels behind your bars and chat')
    p.check('Cooldown glow (orange after use, green when ready)')
    p.check("Hide Blizzard's bar art", ux=0, row_end=False); p.check('Macro names on buttons', ux=210)
    p.buttons(['Align Bars...', 'Open Edit Mode'])
    p.band('Chat', 'AetherChat')
    p.check('Chat fits left of your bars')
    p.check('Show a copy button while you hover the chat')
    p.band('Meter', 'AetherMeter')
    p.check('Show the meter')
    p.choice('Show', ['DPS and HPS', 'DPS only', 'HPS only'], 'DPS and HPS')
    p.band_fold('Fine-tuning', 'fading, sizes, edges', folded=True, n=18)

# ---------- D: every band folds; tuning-only bands start folded ----------
def opt_d(p):
    p.title(*TITLE)
    p.band_fold('Action bars', 'AetherBars')
    p.check('Aether panels behind your bars and chat')
    p.check('Cooldown glow (orange after use, green when ready)')
    p.check("Hide Blizzard's bar art", ux=0, row_end=False); p.check('Macro names on buttons', ux=210)
    p.buttons(['Align Bars...', 'Open Edit Mode'])
    p.band_fold('Chat', 'AetherChat')
    p.check('Chat fits left of your bars')
    p.check('Show a copy button while you hover the chat')
    p.band_fold('Meter', 'AetherMeter')
    p.check('Show the meter')
    p.choice('Show', ['DPS and HPS', 'DPS only', 'HPS only'], 'DPS and HPS')
    p.band_fold('Fading', 'Bars, Chat, Meter', folded=True, n=5)
    p.band_fold('Sizes & edges', 'Bars, XP bar', folded=True, n=5)

# ---------- A on the two busiest tabs ----------
def quests_a(p):
    p.title('Quests & Mobs', 'Your route, the tracker and mob names')
    p.band('Route', 'AetherLedger')
    p.check('Suggest your next quest hub when this one is nearly done')
    p.buttons(['Show Route Now'])
    p.note('Your route, professions and class quests now live in the route window.', 13.5)
    p.more(4, label='What to suggest')
    p.band('Quest tracker', 'AetherLedger')
    p.check("Click a quest's icon in the tracker for directions")
    p.buttons(['Clean Up Quest Log'])
    p.more(3)
    p.band('Mob names', 'AetherMarks')
    p.check('Quest mobs: blue name, purple if named')
    p.check('Rare mobs: orange name, with an alert')
    p.check('Rare Radar: spot rares by their nameplates')
    p.more(2)

def debug_a(p):
    p.title('Help & Debug', 'Versions, errors and your saved setups')
    p.band('Errors', 'All addons')
    p.note('2 new errors caught.', 14.5)
    p.buttons(['Show Error Report', '!Clear Errors...'])
    p.band('Your setups', 'AetherHub')
    p.dropdown('Copy from:', 'Jay')
    p.buttons(['Copy Settings...', 'Save This Setup...'])
    p.more(4)
    p.band('Versions', 'AetherHub')
    p.note('All 12 addons loaded. Hub 1.23.1, Skins 1.7.3, Ledger 1.10.9 ...', 13.5)
    p.band('Developer tools', '')
    p.more(16, label='Reports, memory, window dump, learned data')

def render(selected, fn, out, **kw):
    c = K.Canvas(L.background()); L.window(c, footer_moves=True)
    y = 42
    for name, sub in L.GROUPS:
        if name == 'Your Character': continue
        L.tab(c, y, name, selected=(name == selected), h=36, sub=sub); y += 39
    p = L.Page(c); fn(p, **kw) if kw else fn(p)
    if p.full: p.scrollbar(0.4)
    im = c.done(); im.save(f'out_{out}.png')
    return im

def label(im, s):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 30], fill=(10, 12, 18))
    d.text((12, 6), s, font=K.F(18, 'SemiBold').font_variant(size=18) if hasattr(K.F(18), 'font_variant') else None, fill=GOLD)
    return im

if __name__ == '__main__':
    shots = [('Before (today)', render('Action Bar Area', before, 'fold_before')),
             ('A  More link per band', render('Action Bar Area', opt_a, 'fold_A')),
             ('A, Action bars opened', render('Action Bar Area', opt_a, 'fold_A_open', open_bars=True)),
             ('B  One Show all switch', render('Action Bar Area', opt_b, 'fold_B')),
             ('C  One Fine-tuning band', render('Action Bar Area', opt_c, 'fold_C')),
             ('D  Folding bands', render('Action Bar Area', opt_d, 'fold_D')),
             ('A on Quests & Mobs', render('Quests & Mobs', quests_a, 'fold_A_quests')),
             ('A on Help & Debug', render('Help & Debug', debug_a, 'fold_A_debug'))]
    # zoom of A's first band
    a = shots[1][1]
    box = (int(X(PX - 20)), int(Y(30)), int(X(PR + 20)), int(Y(250)))
    z = a.crop(box); z = z.resize((z.width * 2, z.height * 2), Image.LANCZOS); z.save('out_fold_A_zoom.png')
    print('ok', a.size)
