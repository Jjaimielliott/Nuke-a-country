"""Design-review sheet from review_views.py renders (+ measure.py stats + reload strip). Plain Python + Pillow:
  python compose_review.py out.jpg stats.json td_breach:"Terran Breach" vy_plasma_rifle_v3:"Veydran Plasma Rifle V3"
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "renders", "review")
out, stats_path, cols = sys.argv[1], sys.argv[2], [a.split(":", 1) for a in sys.argv[3:]]
stats = json.load(open(stats_path)) if os.path.exists(stats_path) else {}
ROWS = ["side", "front34", "rear", "close1", "close2", "wire", "wireclose", "materials"]
NAMES = {"side": "Full side view", "front34": "Front three-quarter", "rear": "Rear view", "wire": "Wireframe (game mesh)",
         "wireclose": "Wireframe close-up", "materials": "Material breakdown"}
W, H, HEAD, LEFT = 960, 540, 150, 230
try:
    f_big = ImageFont.truetype("segoeuib.ttf", 34); f_sm = ImageFont.truetype("segoeui.ttf", 22); f_xs = ImageFont.truetype("segoeui.ttf", 18)
except OSError:
    f_big = f_sm = f_xs = ImageFont.load_default()
meta = {m: (json.load(open(os.path.join(R, m + "_review.json"))) if os.path.exists(os.path.join(R, m + "_review.json")) else {}) for m, _ in cols}
strips = {}
for m, _ in cols:
    sp = os.path.join(HERE, "renders", m + "_RELOAD_STRIP.png")
    if os.path.exists(sp):
        strips[m] = Image.open(sp).convert("RGB")
strip = next(iter(strips.values()), None)
sw = LEFT + W * len(cols)
sh = int(strip.height * W / strip.width) if strip else 0
sheet = Image.new("RGB", (sw, HEAD + H * len(ROWS) + (sh + 70 if strip else 0)), (12, 13, 16))
d = ImageDraw.Draw(sheet)
for j, (mod, label) in enumerate(cols):
    x = LEFT + j * W
    d.text((x + 20, 18), label, fill=(240, 240, 245), font=f_big)
    s = stats.get(mod)
    if s:
        d.text((x + 20, 66), f"{s['tris']:,} tris · {s['loose_parts']} parts · {len(s['materials'])} mesh groups · median face {s['median_face_mm2']} mm²", fill=(170, 176, 188), font=f_sm)
        d.text((x + 20, 98), f"{s['tris_per_cm2']} tris/cm² · fine-detail area {s['detail_area_pct']}% · {s['size_m'][0]:.2f} m long", fill=(170, 176, 188), font=f_sm)
    cl = meta[mod].get("closeups", ["close-up 1", "close-up 2"])
    for i, key in enumerate(ROWS):
        p = os.path.join(R, f"{mod}_{key}.png")
        y = HEAD + i * H
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, y))
        if key in ("close1", "close2"):
            d.text((x + 16, y + 10), "Close-up: " + cl[int(key[-1]) - 1], fill=(220, 224, 234), font=f_sm)
        if key == "materials":
            for k, (name, rgb) in enumerate(meta[mod].get("materials", {}).items()):
                lx, ly = x + 16 + (k // 6) * 230, y + 14 + (k % 6) * 28
                d.rectangle((lx, ly + 3, lx + 18, ly + 21), fill=tuple(int(c * 255) for c in rgb))
                d.text((lx + 26, ly), name, fill=(220, 224, 234), font=f_xs)
for i, key in enumerate(ROWS):
    d.text((18, HEAD + i * H + H // 2 - 14), NAMES.get(key, "Close-up"), fill=(200, 204, 214), font=f_sm)
if strip:
    y = HEAD + H * len(ROWS) + 20
    d.text((18, y + 10), "Reload", fill=(200, 204, 214), font=f_sm)
    d.text((LEFT + 20, y), "Reload: overheat → armour opens → vent heat → stabilise → close + recharge", fill=(200, 204, 214), font=f_sm)
    for j, (m, _) in enumerate(cols):
        if m in strips:
            sheet.paste(strips[m].resize((W, sh), Image.LANCZOS), (LEFT + j * W, y + 40))
sheet.save(out, quality=88)
print("saved", out, sheet.size)
