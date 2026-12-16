import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
S = im.width
def px(x, z):
    return ((x + 14 + 610) / 1220 * S, (610 - (z - 9)) / 1220 * S)
d = ImageDraw.Draw(im, "RGBA")
try:
    f = ImageFont.truetype("segoeui.ttf", 30); fb = ImageFont.truetype("segoeuib.ttf", 34)
except Exception:
    f = fb = ImageFont.load_default()
CLOUD = (250, 250, 255); PLANT = (240, 190, 70); MEET = (255, 90, 120)

def arrow(pts, col, w=9):
    p = [px(*q) for q in pts]
    d.line(p, fill=col + (230,), width=w, joint="curve")
    (x1, y1), (x2, y2) = p[-2], p[-1]
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    L = 34
    d.polygon([(x2, y2), (x2 - L * math.cos(a - 0.45), y2 - L * math.sin(a - 0.45)), (x2 - L * math.cos(a + 0.45), y2 - L * math.sin(a + 0.45))], fill=col + (240,))

# cloud chain, clockwise round the rim road
arrow([(206, 494), (330, 380), (470, 150), (500, 90)], CLOUD)
arrow([(516, 73), (450, 0), (420, -200), (345, -385)], CLOUD)
arrow([(332, -397), (150, -430), (-50, -470), (-155, -440)], CLOUD)
arrow([(-168, -439), (-250, -300), (-420, -260), (-440, -248)], CLOUD)
# plant chain: forest -> pools -> racks -> ropewalk -> across the forest trails -> carpet loom
arrow([(20, 185), (35, 130), (12, 70)], PLANT)
arrow([(12, 62), (40, 70), (55, 78)], PLANT, 7)
arrow([(20, 92), (-30, 60), (-150, 40), (-260, 0), (-350, -150), (-430, -230)], PLANT)
# fog column foot and spray reach
cx, cy = px(0, 0); r = 76 / 1220 * S
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 200), width=4)

sites = [
    ("1", "Weighted Loom: lets warp down into the cloud", 206, 494, CLOUD, (-640, 40)),
    ("2", "Pier Loom: fishes cloud up", 516, 73, CLOUD, (-300, -110)),
    ("3", "Spindle Towers: spins cloud yarn", 332, -397, CLOUD, (-560, 30)),
    ("4", "Hoop Loom: dye house", -168, -439, CLOUD, (30, -90)),
    ("5", "Carpet Loom: cord + cloud = new ground", -453, -244, MEET, (30, 20)),
    ("A", "Cutting edge: bark and stalks", 20, 190, PLANT, (30, -20)),
    ("B", "Retting pools in the fog drip", 5, 55, PLANT, (-60, 60)),
    ("C", "Drying racks", 50, 62, PLANT, (40, -10)),
    ("D", "Bundle Hall: ropewalk", 28, 84, PLANT, (40, -40)),
    ("E", "Giant Loom Banyan: the first loom", -124, 324, MEET, (30, -20)),
]
for k, label, x, z, col, off in sites:
    X, Y = px(x, z)
    d.ellipse([X - 22, Y - 22, X + 22, Y + 22], fill=(30, 20, 40, 230), outline=col + (255,), width=5)
    tw = d.textlength(k, font=fb)
    d.text((X - tw / 2, Y - 22), k, font=fb, fill=col)
    tx, ty = X + off[0], Y + off[1]
    tb = d.textbbox((tx, ty), label, font=f)
    d.rectangle([tb[0] - 8, tb[1] - 6, tb[2] + 8, tb[3] + 6], fill=(30, 20, 40, 200))
    d.text((tx, ty), label, font=f, fill=col)

# legend
lg = [("Cloud fibre: caught at the rim, carried clockwise on the Loom Road", CLOUD),
      ("Plant fibre: made inland, carried west on the forest trails", PLANT),
      ("Where they meet", MEET), ("Circle: fog column foot, spray reaches 76 m", (255, 255, 255))]
y = 80
d.rectangle([20, y - 16, 1050, y + len(lg) * 44 + 4], fill=(30, 20, 40, 210))
for t, c in lg:
    d.rectangle([36, y + 8, 76, y + 26], fill=c + (255,)); d.text((92, y), t, font=f, fill=(255, 255, 255)); y += 44
d.text((24, 20), "Pink Hill Zone: fibre layout (north up, Unity x right, z up)", font=fb, fill=(255, 255, 255))
im.save(out, quality=90)
print(out)
