# User 12:40: the size options on their own full screenshot (2560x1600, their
# shield is 25x30 px there, the same scale as our mockups). The current
# emblem is painted out, then the scaled one laid on, sword tips kept put.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import importlib.util
spec = importlib.util.spec_from_file_location('ms', 'minimap_shield_size.py')
src = open('minimap_shield_size.py').read().split("\nOPTS = [")[0]
G = {'__name__': 'ms'}; exec(compile(src, 'ms', 'exec'), G)
SHOT = '/mnt/user-data/uploads/c93c4080-image.png'
CROSS = (2370.5, 56.0)
shot = np.asarray(Image.open(SHOT).convert('RGB')).copy()
mask = np.zeros(shot.shape[:2], np.uint8); mask[16:69, 2349:2394] = 255
clean = cv2.inpaint(shot, mask, 6, cv2.INPAINT_TELEA)
G['REAL'] = Image.fromarray(clean).convert('RGBA'); G['RCX'], G['RCY'] = CROSS
b, a = G['layer'](10 / 24, 10 / 48)
font = ImageFont.truetype(G['M']['FB'], 30)
for k, lab, f in [('A', 'same height as the sun button', 1.43), ('B', 'slightly larger than the sun (recommended)', 1.6),
                  ('C', 'larger still', 1.8)]:
    full = G['place'](b, a, f)
    d = ImageDraw.Draw(full)
    d.rectangle([20, 20, 900, 72], fill=(10, 12, 18)); d.text((34, 28), '%s  %s  (x%.2f)' % (k, lab, f), font=font, fill=(245, 245, 250))
    full.save(G['R'] + 'mock/out_minimap_shield_full_%s.png' % k)
    full.crop((2180, 0, 2560, 440)).resize((760, 880), Image.LANCZOS).save('/tmp/full_%s_zoom.png' % k)
print('done')
