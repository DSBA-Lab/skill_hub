"""Tile rendered pages with labels and layout guides (body x 0.70–12.64 in, bottom 6.75 in).
usage: python contact_sheet.py <png_dir> <out.png> <pages e.g. 4-12,20> [cols]"""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont

src, out, spec = sys.argv[1], sys.argv[2], sys.argv[3]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 3
pages = []
for part in spec.split(','):
    a, _, b = part.partition('-')
    pages += list(range(int(a), int(b or a) + 1))
def load(p):
    f = next(f for f in (f'{src}/pg-{p:02d}.png', f'{src}/pg-{p:03d}.png', f'{src}/pg-{p}.png') if os.path.exists(f))
    im = Image.open(f).convert('RGB'); d = ImageDraw.Draw(im); dpi = im.width / 13.333
    for x in (0.70, 12.64): d.line([(x * dpi, 0), (x * dpi, im.height)], fill='red')
    d.line([(0, 6.75 * dpi), (im.width, 6.75 * dpi)], fill='magenta')
    return im
ims = [load(p) for p in pages]
w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
fonts = glob.glob('/usr/share/fonts/**/NotoSansCJK-Bold.ttc', recursive=True)
font = ImageFont.truetype(fonts[0], 16, index=1) if fonts else ImageFont.load_default()
sheet = Image.new('RGB', (cols * (w + 8), rows * (h + 24)), '#777'); d = ImageDraw.Draw(sheet)
for k, (p, im) in enumerate(zip(pages, ims)):
    x, y = (k % cols) * (w + 8), (k // cols) * (h + 24)
    d.text((x + 2, y + 2), f'p{p}', fill='white', font=font); sheet.paste(im, (x, y + 22))
sheet.save(out); print(out)
