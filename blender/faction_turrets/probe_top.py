"""Top-down renders (camera above, image right = +X, image up = +Y) to read each turret's facing."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

OUT = os.path.join(C.RENDERS, "probe")
for fac, tag, path in C.sources():
    C.reset()
    o = C.import_any(path)
    mn, mx = C.bounds([o])
    C.setup_render(res=(500, 500))
    C.shoot(os.path.join(OUT, tag + "_top.png"), (0, 0, 1), (mn + mx) / 2, max(mx - mn) * 1.15, up="Y")
open(os.path.join(C.RENDERS, "top_DONE.txt"), "w").write("DONE")
