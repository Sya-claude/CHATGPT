"""Complete calc.png downwards with the key rows from the Bills & Topup post,
rebuilding the left key column that the Instagram overlay covers."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
src, asset, out = sys.argv[1:]
F = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
a = np.asarray(Image.open(src).convert('RGB').crop((90, 1190, 1120, 1952))).astype(float).copy()
H = a.shape[0]
D = 174
def blank(x0, x1, y0, y1, w=5):
    """Wipe a glyph by blending across each row of the key face."""
    l = b[y0:y1, x0-w:x0].mean(1, keepdims=True); r = b[y0:y1, x1:x1+w].mean(1, keepdims=True)
    t = np.linspace(0, 1, x1-x0)[None, :, None]
    b[y0:y1, x0:x1] = l*(1-t) + r*t
b = a.copy()
blank(268, 364, 455, 512); blank(281, 353, 568, 656); blank(281, 353, 708, H)
b[430:H, 236:245] = b[430:H, 410:419]
a[430:H, 236-D:244] = np.concatenate([b[430:H, 236:410], a[430:H, 410:418]], 1)
edge = a[398:426, :62].mean(0)
a[426:H, :62] = edge
a[600:H, 955:] = a[575:600, 955:].mean(0)
# rows 3-5 repeat row 2 with its glyphs wiped
b = a.copy()
for x0, x1 in ((107, 179), (281, 353), (452, 532), (622, 714), (792, 896)):
    blank(x0, x1, 566, 658)
P = 140; strip = b[547:547+P].copy()
drift = strip[:3].mean(0) - strip[-3:].mean(0)
strip += np.linspace(-.5, .5, P)[:, None, None]*drift
f = np.linspace(0, 1, 8)[:, None, None]
strip[:8] = b[547:555]*f + strip[:8]*(1-f)
a = np.concatenate([a[:687], strip, strip, strip, np.repeat(strip[:1], 34, 0)])
H = a.shape[0]
im = Image.fromarray(a.clip(0, 255).astype('uint8'))
k = 1907/962
im = im.crop((22, 24, 984, H)).resize((1907, round((H-24)*k)), Image.LANCZOS)
def glyph(t, cx, cy, size, w=0):
    f = ImageFont.truetype(F, round(size*k)); p = ((cx-22)*k, (cy-24)*k)
    sh = Image.new('L', im.size); ImageDraw.Draw(sh).text((p[0]+3, p[1]+5), t, 170, f, anchor='mm')
    im.paste((190, 70, 115), (0, 0), sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text(p, t, (253, 250, 250), f, anchor='mm', stroke_width=w, stroke_fill=(253, 250, 250))
glyph('ON', 141, 483, 51, 2); glyph('7', 143, 612, 100)
for r, row in enumerate(('456×÷', '123+−', ('0', '00', '.', '√', '='))):
    for c, t in enumerate(row):
        glyph(t, (143, 317, 491, 667, 846)[c], 612+P*(r+1), 88 if t == '00' else 100)
top = Image.open(asset).convert('RGBA')
al = Image.new('L', im.size, 0); W, h = im.size
ImageDraw.Draw(al).rounded_rectangle((0, -300, W-1, h-1), 170, fill=255)
# bottom bevel to match the moulded edge
inner = Image.new('L', im.size, 0); ImageDraw.Draw(inner).rounded_rectangle((-60, -300, W+60, h-26), 190, fill=255)
inner = inner.filter(ImageFilter.GaussianBlur(9))
im = Image.composite(im, Image.blend(im, Image.new('RGB', im.size, (214, 92, 138)), .45), inner)
al.paste(top.getchannel('A').crop((0, 0, 1907, 770)), (0, 0))
y = np.arange(im.height); m = np.clip((790-y)/60, 0, 1)[:, None]
m = Image.fromarray((np.broadcast_to(m, (im.height, 1907))*255).astype('uint8'))
t = im.copy(); t.paste(top.convert('RGB'), (0, 0))
res = Image.composite(t, im, m); res.putalpha(al); res.save(out); print(res.size)
