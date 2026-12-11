"""Axiom Collective - Hard-Light Blade, v3 (2026-12-10 full redesign; v1 and v2 kept untouched).

There is NO solid blade. The blade is pure hard-light, built as three energy layers that ship as their own
rig parts so the game can materialise / dissolve them:
  * Blade  - a razor-thin white-hot core plane plus two glowing edge filaments (opaque Neon in Roblox)
  * Aura   - a wider translucent field around the core (Roblox: Neon at ~0.6 transparency)
  * Motes  - small suspended light shards drifting along the blade
The hilt is the hardware:
  * EMITTER: a titanium collar ringed by four open ceramic claws the blade grows out of
  * FLOATING GUARD: two swept ceramic guard wings held off the emitter on magnetic nodes with field lines,
    and four suspended energy diamonds around the collar (Orbit part; spins)
  * GRIP: turned titanium core, ribbed polymer wrap, ceramic spine panels with glow channels, activation stud
  * POMMEL: stepped cap, floating hard-light ring and a counterweight shard
Blade along +X, edge up (+Z), flat faces +/-Y, metres.

Equip / un-equip: the materialise effect (blade parts grow from 0 to full length on equip, vanish on holster)
needs a small client script. That is game code, so it is not added until approved.
"""
from axiom3_kit import *
import bpy

GAME_ID = "AxiomHardlightBlade"
ID = "AXHardlightBladeV3"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.6
TRANSLUCENT = {"Aura_Glow": 0.28}
BX0, BX1 = 0.052, 0.760        # blade root / tip
DETAILS = [((0.00, 0, 0.0), (0.40, -1.0, 0.35), 0.30), ((0.40, 0, 0.0), (0.3, -1.0, 0.3), 0.50)]
CLOSEUPS = [("emitter: open claws, floating guard wings, suspended diamonds", (0.020, 0, 0.0), (0.45, -1.0, 0.35), 0.18),
            ("hilt: ribbed grip, glow channels, pommel ring", (-0.110, 0, 0.0), (0.30, -1.0, 0.30), 0.22)]


def _field_mat():
    """hard-light field: soft blue emission, dense where you look straight through it and fading out at the
    silhouette, so the blade reads as light between its edge filaments, not a solid slab.
    Built on wlib.surface() (keeps the bake channel nodes); only the BSDF alpha is driven by viewing angle."""
    m = surface("AX3_BladeField", srgb(110, 175, 255), 0.3, 0.0, grime=0.0, noise=0.0, emit=srgb(90, 165, 255), emit_strength=7.0)
    N, L = m.node_tree.nodes, m.node_tree.links
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.55
    L.new(lw.outputs["Facing"], inv.inputs[1]); L.new(inv.outputs[0], pw.inputs[0]); L.new(pw.outputs[0], mul.inputs[0])
    L.new(mul.outputs[0], N["BSDF"].inputs["Alpha"])
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_backface_culling", False)):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    return m


def materials():
    import axiom3_kit
    M = axiom3_kit.materials()
    M["field"] = _field_mat()
    return M


def blade_keys(h0, hmax, hw):
    """(x, top, bottom, half-width) keys for an energy layer: grows from the emitter, broad belly, long taper to a point"""
    L = BX1 - BX0
    return [(BX0, h0, -h0 * 0.7, hw * 0.6), (BX0 + 0.06 * L, hmax * 0.85, -hmax * 0.55, hw), (BX0 + 0.40 * L, hmax, -hmax * 0.62, hw),
            (BX0 + 0.80 * L, hmax * 0.62, -hmax * 0.36, hw * 0.8), (BX1 - 0.004, 0.0008, -0.0004, hw * 0.2)]


def build(M):
    # ================================================================ energy blade (no solid mesh)
    with rig("Blade"):
        core = shell("blade_core", blade_keys(0.0020, 0.0042, 0.0007), p=2.0, nx=64, na=16)
        finish(core, G, M["core"], bevel=0.0)
        L = BX1 - BX0
        top = [(BX0 + 0.004, 0.0, 0.0048), (BX0 + 0.06 * L, 0.0, 0.0150), (BX0 + 0.40 * L, 0.0, 0.0174), (BX0 + 0.80 * L, 0.0, 0.0108), (BX1 + 0.006, 0.0, 0.0)]
        bot = [(BX0 + 0.004, 0.0, -0.0034), (BX0 + 0.06 * L, 0.0, -0.0098), (BX0 + 0.40 * L, 0.0, -0.0110), (BX0 + 0.80 * L, 0.0, -0.0064), (BX1 + 0.006, 0.0, 0.0)]
        finish(tube("edge_top", top, 0.0011, r1=0.0004, segs=8), G, M["glow"], bevel=0.0)
        finish(tube("edge_bot", bot, 0.0011, r1=0.0004, segs=8), G, M["glow"], bevel=0.0)
    with rig("Aura"):
        finish(shell("blade_aura", blade_keys(0.0060, 0.0190, 0.0042), p=2.0, nx=48, na=24), G, M["field"], bevel=0.0)
    with rig("Motes"):
        import random
        rnd = random.Random(7)
        for k in range(16):
            x = BX0 + 0.05 + (BX1 - BX0 - 0.10) * k / 15 + rnd.uniform(-0.01, 0.01)
            z = rnd.uniform(-0.010, 0.020) * (1.0 - (x - BX0) / (BX1 - BX0) * 0.6)
            y = rnd.choice((1, -1)) * rnd.uniform(0.006, 0.012)
            finish(shard("mote", (x, y, z), rnd.uniform(0.0010, 0.0018), stretch=1.6), G, M["core"], bevel=0.0)

    # ================================================================ emitter collar + open claws
    finish(lathe("emitter", [(0.050, 0.0080), (0.046, 0.0130), (0.036, 0.0142), (0.030, 0.0128), (0.022, 0.0128), (0.018, 0.0150), (0.008, 0.0150), (0.004, 0.0124)],
                 "X", 0.0, 0.0, segs=40), T, M["titanium"], bevel=0.0)
    finish(cyl("emitter_mouth", 0.0074, 0.0500, 0.0512, "X", 0.0, 0.0, segs=24), G, M["core"], bevel=0.0)
    for k in range(4):
        a = 45 + 90 * k
        cl = ext_xz("claw", rounded([(0.016, 0.0150), (0.046, 0.0172), (0.074, 0.0118), (0.070, 0.0098), (0.044, 0.0136), (0.016, 0.0122)],
                                     [0.001, 0.003, 0.0012, 0.001, 0.002, 0.001]), -0.0034, 0.0034)
        rotate(cl, a, "X", (0.0, 0.0, 0.0))
        finish(cl, B, M["ceramic"], bevel=0.0006, segs=2)
        an = math.radians(a)
        finish(tube("claw_glow", [(0.024, -0.0170 * math.sin(an), 0.0170 * math.cos(an)), (0.060, -0.0140 * math.sin(an), 0.0140 * math.cos(an))], 0.0009, segs=6),
               G, M["glow"], bevel=0.0)

    # ================================================================ floating guard (wings + suspended diamonds)
    for s in (1, -1):                                  # wings above (edge side) and below
        w = ext_xz("guard_wing", rounded([(-0.004, s * 0.0230), (0.030, s * 0.0300), (0.046, s * 0.0560), (0.036, s * 0.0600), (0.010, s * 0.0400), (-0.012, s * 0.0300)],
                                         [0.002, 0.004, 0.002, 0.003, 0.004, 0.002]), -0.0060, 0.0060)
        cut(w, [rbox("wing_slot", (0.016, 0.0, s * 0.0360), (0.016, 0.03, 0.0040), 0.0018)])
        finish(w, B, M["ceramic"], bevel=0.0012, segs=3)
        finish(ext_xz("wing_trim", rounded([(0.002, s * 0.0262), (0.024, s * 0.0306), (0.022, s * 0.0290), (0.000, s * 0.0250)], 0.0006), -0.0068, 0.0068),
               T, M["titanium"], bevel=0.0003)
        for y in (0.0062, -0.0062):
            finish(ext_xz("wing_neon", band([(0.032, s * 0.0330), (0.042, s * 0.0540)], 0.0020), *sorted((y, y + math.copysign(0.0008, y)))), G, M["glow"], bevel=0.0)
        # magnetic suspension: node on the collar, node on the wing, field lines across the gap
        finish(cyl("mag_collar", 0.0030, s * 0.0150, s * 0.0168, "Z", 0.012, 0.0, segs=16), T, M["steel"], bevel=0.0003)
        finish(cyl("mag_wing", 0.0030, s * 0.0230, s * 0.0214, "Z", 0.006, 0.0, segs=16), T, M["steel"], bevel=0.0003)
        for dy in (-0.0018, 0.0018):
            finish(tube("field", [(0.009, dy, s * 0.0168), (0.0075, dy, s * 0.0214)], 0.0005, segs=6, per=1), G, M["plasma"], bevel=0.0)
    with rig("Orbit"):
        for k in range(4):
            a = math.radians(90 * k)
            finish(shard("diamond", (0.026, 0.0240 * math.cos(a), 0.0240 * math.sin(a)), 0.0030, stretch=1.8), G, M["glow"], bevel=0.0)
        finish(ring_x("orbit_ring", 0.026, 0.0, 0.0240, 0.0006), G, M["plasma"], bevel=0.0)

    # ================================================================ grip
    finish(lathe("grip_core", [(0.004, 0.0118), (-0.004, 0.0124), (-0.150, 0.0124), (-0.156, 0.0118)], "X", 0.0, 0.0, segs=32), D, M["inner"], bevel=0.0)
    for k in range(9):                                   # ribbed polymer wrap
        x = -0.012 - k * 0.0150
        finish(lathe("wrap", [(x, 0.0124), (x - 0.002, 0.0142), (x - 0.011, 0.0142), (x - 0.013, 0.0124)], "X", 0.0, 0.0, segs=32), D, M["polymer"], bevel=0.0)
    for s in (1, -1):                                    # ceramic spine panels with glow channels (top and bottom)
        sp = ext_xz("spine", rounded([(0.002, s * 0.0138), (-0.150, s * 0.0138), (-0.154, s * 0.0168), (-0.120, s * 0.0180), (-0.020, s * 0.0180), (0.004, s * 0.0160)],
                                     [0.001, 0.001, 0.002, 0.004, 0.004, 0.002]), -0.0062, 0.0062)
        cut(sp, seams([-0.070], 0.0, s * 0.0160, 0.006, depth=0.02))
        finish(sp, B, M["ceramic"], bevel=0.0008, segs=2)
        for y in (0.0063, -0.0063):
            finish(ext_xz("spine_neon", band([(-0.010, s * 0.0160), (-0.140, s * 0.0160)], 0.0016), *sorted((y, y + math.copysign(0.0007, y)))), G, M["glow"], bevel=0.0)
        for x in (-0.012, -0.138):
            screw(M, (x, 0.0062 * s, s * 0.0160), "Y", s, r=0.0012)
    finish(cyl("stud", 0.0034, 0.0180, 0.0210, "Z", -0.030, 0.0, segs=16), T, M["steel"], bevel=0.0004)   # activation stud on the spine
    finish(cyl("stud_glow", 0.0020, 0.0210, 0.0216, "Z", -0.030, 0.0, segs=12), G, M["core"], bevel=0.0)

    # ================================================================ pommel
    finish(lathe("pommel", [(-0.150, 0.0140), (-0.158, 0.0160), (-0.166, 0.0160), (-0.170, 0.0130), (-0.176, 0.0130), (-0.182, 0.0090), (-0.186, 0.0040)],
                 "X", 0.0, 0.0, segs=40), T, M["titanium"], bevel=0.0)
    finish(cyl("pommel_band", 0.0164, -0.1630, -0.1610, "X", 0.0, 0.0, segs=40), G, M["glow"], bevel=0.0)
    finish(ring_x("pommel_ring", -0.176, 0.0, 0.0200, 0.0014), G, M["glow"], bevel=0.0)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        finish(box("ring_node", (-0.176, 0.0200 * math.cos(a), 0.0200 * math.sin(a)), (0.0040, 0.0028, 0.0028), rot=[("X", 120 * k)]), T, M["steel"], bevel=0.0003)
    finish(shard("counterweight", (-0.198, 0.0, 0.0), 0.0050, stretch=2.0), G, M["glow"], bevel=0.0)
