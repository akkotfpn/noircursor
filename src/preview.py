import sys
from cursors import *
from PIL import Image, ImageDraw
tiles = []
for role, label, fname, fn, hs, anchor, anim in ROLES:
    L = render(fn, 128, 40 if anim else None)
    tiles.append((label, L.image(128)))
cols = 6; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 170, rows * 190 * 2), (0, 0, 0))
d = ImageDraw.Draw(sheet)
for i, (lab, im) in enumerate(tiles):
    for k, bg in enumerate([(28, 30, 34), (225, 228, 232)]):
        x = (i % cols) * 170; y = (i // cols) * 380 + k * 190
        d.rectangle([x, y, x + 169, y + 189], fill=bg)
        sheet.paste(im, (x + 21, y + 10), im)
        d.text((x + 6, y + 172), lab, fill=(150, 150, 150))
sheet.save('sheet.png')
