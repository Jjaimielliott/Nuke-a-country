"""Side-by-side quality sheet from compare.py renders (+ measure.py stats). Plain Python + Pillow:
  python compose_compare.py out.png stats.json td_breach:"Terran Breach" vy_plasma_rifle:"Veydran v1" ...
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
out, stats_path, cols = sys.argv[1], sys.argv[2], [a.split(":", 1) for a in sys.argv[3:]]
stats = json.load(open(stats_path)) if os.path.exists(stats_path) else {}
ROWS = [("beauty", "Game mesh, 3/4"), ("detail1", "Receiver close-up"), ("detail2", "Muzzle close-up"),
        ("wire", "Wireframe"), ("wiredetail", "Wireframe, receiver")]
W, H, HEAD, LEFT = 900, 500, 150, 210
try:
    f_big = ImageFont.truetype("segoeuib.ttf", 34); f_sm = ImageFont.truetype("segoeui.ttf", 22)
except OSError:
    f_big = f_sm = ImageFont.load_default()
sheet = Image.new("RGB", (LEFT + W * len(cols), HEAD + H * len(ROWS)), (12, 13, 16))
d = ImageDraw.Draw(sheet)
for j, (mod, label) in enumerate(cols):
    x = LEFT + j * W
    d.text((x + 20, 18), label, fill=(240, 240, 245), font=f_big)
    s = stats.get(mod)
    if s:
        d.text((x + 20, 66), f"{s['tris']:,} tris · {s['loose_parts']} parts · median face {s['median_face_mm2']} mm²", fill=(170, 176, 188), font=f_sm)
        d.text((x + 20, 98), f"{s['tris_per_cm2']} tris/cm² · fine-detail area {s['detail_area_pct']}%", fill=(170, 176, 188), font=f_sm)
    for i, (key, _) in enumerate(ROWS):
        p = os.path.join(HERE, "renders", "compare", f"{mod}_{key}.png")
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, HEAD + i * H))
for i, (_, name) in enumerate(ROWS):
    d.text((18, HEAD + i * H + H // 2 - 14), name, fill=(200, 204, 214), font=f_sm)
sheet.save(out, quality=88)
print("saved", out, sheet.size)
