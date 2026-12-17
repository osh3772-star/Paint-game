"""SEA_Ferry_A v2 — asymmetric workboat, high-quality rebuild.
Blender 4.2.16 headless. Origin: waterline centre (hull -0.60 .. +3.60).
Bow toward -Y (Blender) == +Z (Unity). PBR textures baked per object.
Target ~10x the old 5400-tri budget (~40-54k tris).
Groups: hull (subdiv 2) / hard (bevel + subdiv 1) / smooth (subdiv 1) /
flag (sharp only), joined into one Body mesh.
HQ2A pass (2026-12-17): raked finer bow (was blunt), stem ridge + bow
fenders + foredeck anchor, hull side plate seams + porthole rims +
waterline 'collect' stripe (was flat white), bridge wings, funnel ladder,
masthead lens, Radar hub + top stripe. PBR variation strengthened in
jd2_lib (shell mottle, rust coverage). Radar pivot / sockets unchanged.
Usage: blender -b --factory-startup -noaudio --python build_SEA_Ferry_A.py
"""
import bpy
import os
import sys
import json
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2_lib as J

ID = 'SEA_Ferry_A'
TARGET = (5.40, 10.00, 4.20)
TRI_TARGET = 54000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, 'export')
TEXTURES = os.path.join(EXPORT, 'textures')
PREVIEW = os.path.join(ROOT, 'preview')
for d in (EXPORT, TEXTURES, PREVIEW):
    os.makedirs(d, exist_ok=True)

KEEL = -0.60


def ring(hw, deck_z):
    return [(0.0, KEEL),
            (hw * 0.25, KEEL + 0.01),
            (hw * 0.50, KEEL + 0.05),
            (hw * 0.72, KEEL + 0.12),
            (hw * 0.88, -0.22),
            (hw * 0.96, -0.10),
            (hw * 1.00, 0.12),
            (hw * 1.00, 0.45),
            (hw * 0.99, 0.80),
            (hw * 0.98, 1.20),
            (hw * 0.96, 1.55),
            (hw * 0.93, 1.85),
            (hw * 0.92, deck_z),
            (hw * 0.50, deck_z),
            (0.0, deck_z),
            (-hw * 0.50, deck_z),
            (-hw * 0.92, deck_z),
            (-hw * 0.93, 1.85),
            (-hw * 0.96, 1.55),
            (-hw * 0.98, 1.20),
            (-hw * 0.99, 0.80),
            (-hw * 1.00, 0.45),
            (-hw * 1.00, 0.12),
            (-hw * 0.96, -0.10),
            (-hw * 0.88, -0.22),
            (-hw * 0.72, KEEL + 0.12),
            (-hw * 0.50, KEEL + 0.05),
            (-hw * 0.25, KEEL + 0.01)]


def hull_mat(y, z, span):
    if z < -0.05:
        return 'corroded'
    if 0.75 < z < 1.25:
        return 'signal'
    return 'shell'


def hull_hw(y):
    """Half-width of the hull at along-position y, interpolated from the
    loft sections in build(). HQ2A helper for surface details."""
    secs = [(-5.02, 0.02), (-4.7, 0.42), (-4.3, 0.92), (-3.8, 1.60),
            (-3.2, 2.00), (-2.5, 2.30), (-1.5, 2.55), (-0.5, 2.68),
            (0.5, 2.70), (1.5, 2.70), (2.5, 2.68), (3.5, 2.62),
            (4.3, 2.58), (4.8, 2.56), (5.0, 2.55)]
    if y <= secs[0][0]:
        return secs[0][1]
    if y >= secs[-1][0]:
        return secs[-1][1]
    for (y0, hw0), (y1, hw1) in zip(secs, secs[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return hw0 + (hw1 - hw0) * t
    return secs[-1][1]


def build():
    J.new_scene()
    proc = J.make_proc_materials()
    groups = []

    # ---------- hull group (organic loft, subdiv 2) ----------
    mb = J.MB()
    # HQ2A: raked finer bow (was blunt): tip finer + higher, next two
    # sections narrower so the bow reads pointed from the front
    secs = [(-5.02, 0.02, 2.55), (-4.7, 0.42, 2.44), (-4.3, 0.92, 2.38),
            (-3.8, 1.60, 2.28), (-3.2, 2.00, 2.20), (-2.5, 2.30, 2.12),
            (-1.5, 2.55, 2.05), (-0.5, 2.68, 2.00), (0.5, 2.70, 2.00),
            (1.5, 2.70, 2.00), (2.5, 2.68, 2.02), (3.5, 2.62, 2.05),
            (4.3, 2.58, 2.08), (4.8, 2.56, 2.10), (5.0, 2.55, 2.10)]
    mb.loft([(y, ring(hw, dz)) for (y, hw, dz) in secs], hull_mat,
            cap_end='shell')
    hull_obj, n = mb.build('hull', proc)
    t = J.finish(hull_obj, subdiv=2)
    print('GROUP hull base=%d finished=%d' % (n, t))
    groups.append(hull_obj)

    # ---------- hardA group (big masses, bevel + subdiv 1) ----------
    mb = J.MB()
    mb.box(0.85, -1.0, 2.75, 2.6, 3.4, 1.5, 'shell')       # cabin
    mb.box(0.85, -1.0, 3.05, 2.72, 3.52, 0.5, 'rubber')     # window band
    mb.box(0.85, -1.0, 3.54, 2.8, 3.6, 0.12, 'shell')       # roof (top 3.60)
    for wy in (-2.5, -1.5, -0.5, 0.5):
        mb.box(0.85, wy, 3.05, 2.74, 0.08, 0.54, 'shell')   # mullions
    mb.cyl(-1.3, 2.6, 2.75, 0.45, 0.45, 1.5, 24, 'corroded')  # funnel
    mb.cyl(-1.3, 2.6, 3.42, 0.48, 0.48, 0.25, 24, 'signal')
    mb.cyl(-1.3, 2.6, 2.10, 0.52, 0.52, 0.12, 24, 'rubber')
    mb.box(-1.2, 3.6, 2.65, 1.7, 1.7, 1.3, 'signal')        # container
    mb.box(-1.2, 3.6, 3.42, 1.5, 1.5, 0.20, 'corroded')     # flat lid
    hardA_obj, n = mb.build('hardA', proc)
    t = J.finish(hardA_obj, bevel_width=0.03, bevel_segments=3, subdiv=1)
    print('GROUP hardA base=%d finished=%d' % (n, t))
    groups.append(hardA_obj)

    # ---------- hardB group (chunky fittings, bevel only) ----------
    mb = J.MB()
    mb.box(0.0, 5.12, -0.15, 0.10, 0.45, 0.90, 'corroded')  # rudder
    for sx in (-1, 1):
        mb.box(sx * 2.58, 0.6, 2.28, 0.10, 7.6, 0.55, 'shell')
    mb.box(0.0, 4.82, 2.28, 5.0, 0.10, 0.55, 'shell')
    mb.box(1.6, 2.2, 2.06, 1.2, 1.0, 0.12, 'shell')         # hatches
    mb.box(-1.7, -2.6, 2.06, 1.0, 1.2, 0.12, 'shell')
    for (bx, by, bz) in ((0.9, 4.2, 2.42), (1.5, 4.2, 2.42),
                         (1.2, 3.4, 2.39)):
        # HQ2A fix: barrels sit ON the deck (bottom 0.01 embedded; was
        # 0.08 sunk, which read as a 0.05 gap to the probe)
        mb.cyl(bx, by, bz, 0.26, 0.26, 0.70, 12, 'corroded')  # barrels
    mb.box(-0.2, 4.3, 2.35, 0.8, 0.8, 0.7, 'shell')         # crate
    mb.cyl_axis((0.0, -4.3, 2.50), (1, 0, 0), 0.22, 0.60, 12, 'corroded')
    mb.box(0.0, -4.3, 2.32, 0.70, 0.30, 0.12, 'shell')      # windlass
    for (vx, vy) in ((1.9, -2.8), (-0.4, 3.9)):
        mb.cyl(vx, vy, 2.30, 0.09, 0.09, 0.50, 10, 'corroded')  # vents
        mb.cyl(vx, vy, 2.60, 0.20, 0.16, 0.12, 10, 'shell')
    hardB_obj, n = mb.build('hardB', proc)
    t = J.finish(hardB_obj, bevel_width=0.03, bevel_segments=3)
    print('GROUP hardB base=%d finished=%d' % (n, t))
    groups.append(hardB_obj)

    # ---------- smooth group (curved/small forms, sharp only) ----------
    mb = J.MB()
    for sx in (-1, 1):
        mb.box(sx * 2.58, 0.6, 2.58, 0.12, 7.6, 0.06, 'signal')
        mb.box(sx * 2.58, 0.6, 2.45, 0.06, 7.6, 0.35, 'signal')  # mid rail
        for fy in (-3.0, -1.5, 0.5, 2.5, 4.0):
            # HQ2A fix: -3.5 bolt hung 0.27 past the rail end (rail ends
            # -3.2); bolts now 0.08/0.37 so they read as heads on the rail
            mb.box(sx * 2.58, fy, 2.45, 0.08, 0.08, 0.37, 'corroded')
    mb.box(0.0, 4.82, 2.58, 5.0, 0.12, 0.06, 'signal')
    for i in range(8):
        y = 2.80 + i * 0.23
        mb.box(-2.06, y, 2.65, 0.04, 0.08, 1.20, 'shell')
        mb.box(-0.34, y, 2.65, 0.04, 0.08, 1.20, 'shell')
    for i in range(12):
        x = -2.2 + i * 0.4
        mb.box(x, 1.2, 2.02, 0.04, 4.0, 0.01, 'rubber')  # deck seams
    mb.cyl(0.0, -3.6, 2.80, 0.09, 0.12, 1.6, 12, 'corroded')  # mast
    mb.cyl(0.0, -3.6, 2.15, 0.16, 0.16, 0.3, 12, 'rubber')
    mb.cyl(0.24, -3.6, 3.05, 0.12, 0.12, 0.20, 10, 'rubber')  # searchlight
    mb.box(0.24, -3.6, 3.18, 0.14, 0.14, 0.06, 'lens')
    mb.box(-0.14, -3.6, 3.30, 0.08, 0.10, 0.10, 'signal')     # nav lights
    mb.box(0.14, -3.6, 3.30, 0.08, 0.10, 0.10, 'collect')
    mb.grill(-0.83, 2.6, 2.80, 0.20, 0.70, 5, 'rubber', facing='x')
    mb.cyl(-1.95, 2.35, 2.50, 0.07, 0.07, 1.00, 10, 'rubber')  # exhausts
    mb.cyl(-1.95, 2.85, 2.50, 0.07, 0.07, 1.00, 10, 'rubber')
    mb.box(2.18, -0.2, 2.60, 0.06, 0.7, 1.2, 'corroded')       # door
    mb.handle(2.22, -0.2, 2.60, 0.30, 'rubber')
    for sx in (2.17, -0.47):
        mb.box(sx, -1.7, 2.60, 0.04, 1.4, 0.30, 'team')  # cabin stripes
    mb.strut((-1.9, 0.6, 2.0), (-1.9, 0.6, 3.1), 0.10, 10, 'corroded')  # davit
    mb.strut((-1.9, 0.6, 3.1), (-2.6, 0.6, 2.6), 0.07, 8, 'corroded')
    mb.strut((-1.9, 0.6, 3.1), (-1.2, 0.6, 2.6), 0.07, 8, 'corroded')
    mb.box(-2.6, 0.6, 2.45, 0.25, 0.25, 0.3, 'rubber')
    for sx in (-1, 1):
        for fy in (-3.0, -1.0, 1.0, 3.0):
            # HQ2A fix: fender x follows the hull (was fixed 2.55, so the
            # -3.0 pair floated 0.30 off the narrow stern); centre =
            # hull_hw-0.04 embeds 0.15 and protrudes 0.13
            mb.cyl(sx * (hull_hw(fy) - 0.04), fy, 0.9, 0.14, 0.14, 0.5,
                   10, 'rubber')  # fenders
    for (py, phw) in ((-2.5, 2.30), (-1.0, 2.60), (0.5, 2.70), (2.0, 2.70),
                     (3.0, 2.70), (4.0, 2.62)):
        for sx in (-1, 1):
            px = sx * phw * 0.97
            mb.cyl_axis((px, py, 1.50), (1, 0, 0), 0.16, 0.06, 10, 'corroded')
            mb.cyl_axis((px + sx * 0.01, py, 1.50), (1, 0, 0), 0.11, 0.07,
                        10, 'rubber')
            # HQ2A: porthole rim ring around each disc
            mb.cyl_axis((px, py, 1.50), (1, 0, 0), 0.21, 0.04, 12,
                        'shell_dark')
    mb.torus_arc(1.6, 3.8, 2.12, 0.28, 0.07, 360, 16, 8, 'collect')
    mb.torus_arc(1.0, -3.4, 2.30, 0.26, 0.06, 360, 16, 8, 'collect')
    mb.torus_arc(-1.7, 1.8, 2.12, 0.30, 0.07, 360, 16, 8, 'rubber')
    mb.torus_arc(1.8, -0.6, 2.12, 0.24, 0.06, 360, 14, 8, 'rubber')
    mb.handle(1.6, 2.75, 2.16, 0.30, 'corroded')
    mb.handle(-1.7, -2.0, 2.16, 0.30, 'corroded')
    for (bx, by) in ((-1.2, -3.6), (1.2, -3.6), (-1.6, 4.3), (1.6, 4.3)):
        mb.cyl(bx - 0.12, by, 2.20, 0.07, 0.07, 0.30, 8, 'corroded')
        mb.cyl(bx + 0.12, by, 2.20, 0.07, 0.07, 0.30, 8, 'corroded')
        mb.box(bx, by, 2.34, 0.40, 0.10, 0.08, 'corroded')
    # anchor chain: 12 links hanging from the windlass to the anchor
    for k in range(12):
        y = -4.05 - k * 0.04
        z = 2.28 - k * 0.015
        mb.torus_arc(0.3, y, z, 0.09, 0.025, 360, 8, 5, 'rubber')
    mb.box(0.6, -4.3, 2.33, 0.25, 0.45, 0.10, 'corroded')   # anchor
    mb.strut((0.0, -4.3, 2.32), (0.55, -4.3, 2.32), 0.03, 6, 'rubber')
    for (lx, ly) in ((-1.0, -3.8), (1.0, -3.8), (-2.2, 4.4), (2.2, 4.4)):
        mb.cyl(lx, ly, 2.25, 0.05, 0.05, 0.40, 8, 'corroded')
        mb.cyl(lx, ly, 2.48, 0.09, 0.09, 0.08, 8, 'collect')
    # lifeboat (lofted, 5 sections)
    def boat_ring(cx, w):
        return [(cx, 2.32), (cx + 0.7 * w, 2.35), (cx + w, 2.55),
                (cx + 0.95 * w, 2.75), (cx + 0.6 * w, 2.85), (cx, 2.85),
                (cx - 0.6 * w, 2.85), (cx - 0.95 * w, 2.75),
                (cx - w, 2.55), (cx - 0.7 * w, 2.35)]
    mb.loft([(1.55, boat_ring(1.9, 0.20)), (1.9, boat_ring(1.9, 0.38)),
             (2.6, boat_ring(1.9, 0.45)), (3.3, boat_ring(1.9, 0.38)),
             (3.65, boat_ring(1.9, 0.20))],
            lambda y, z, s: 'collect', cap_start='shell', cap_end='shell')
    mb.box(1.9, 2.0, 2.15, 0.9, 0.20, 0.34, 'corroded')     # cradles
    mb.box(1.9, 3.2, 2.15, 0.9, 0.20, 0.34, 'corroded')
    mb.strut((2.45, 1.7, 2.05), (2.45, 1.7, 3.00), 0.06, 8, 'corroded')
    mb.strut((2.45, 3.5, 2.05), (2.45, 3.5, 3.00), 0.06, 8, 'corroded')
    mb.strut((2.45, 1.7, 3.00), (1.9, 1.7, 3.00), 0.05, 8, 'corroded')
    mb.strut((2.45, 3.5, 3.00), (1.9, 3.5, 3.00), 0.05, 8, 'corroded')
    smooth_obj, n = mb.build('smooth', proc)
    t = J.finish(smooth_obj)
    print('GROUP smooth base=%d finished=%d' % (n, t))
    groups.append(smooth_obj)

    # ---------- flag group (thin pennant, sharp only) ----------
    mb = J.MB()
    mb.set_mat('team')
    mb.box(0.21, -3.6, 3.28, 0.42, 0.03, 0.22, 'team')
    flag_obj, n = mb.build('flag', proc)
    t = J.finish(flag_obj)
    print('GROUP flag base=%d finished=%d' % (n, t))
    groups.append(flag_obj)

    # ---------- HQ2A group (bow / side / deck detail, bevel only) ----------
    mb = J.MB()
    # stem ridge on the bow centreline (follows the raked stem)
    for (sy, sz, sh) in ((-5.00, 0.80, 1.30), (-4.99, 1.85, 0.90),
                         (-4.98, 2.40, 0.40)):
        mb.box(0.0, sy, sz, 0.08, 0.10, sh, 'corroded')
    # bow fenders (vertical, on the bow sides)
    for sx in (-1, 1):
        mb.cyl(sx * 0.55, -4.55, 1.20, 0.12, 0.12, 1.00, 10, 'rubber')
    # foredeck anchor beside the windlass
    mb.box(0.50, -4.30, 2.42, 0.25, 0.45, 0.10, 'corroded')
    mb.box(0.50, -4.30, 2.50, 0.10, 0.12, 0.12, 'rubber')
    # hull side plate seams (vertical rubber strips, both sides)
    for py in (-3.5, -2.0, -0.5, 1.0, 2.5, 4.0):
        hw = hull_hw(py)
        for sx in (-1, 1):
            mb.box(sx * hw * 0.99, py, 1.00, 0.05, 0.06, 1.50, 'rubber')
    # waterline 'collect' stripe, both sides, in segments
    for (y0, y1) in ((-4.0, -2.0), (-1.5, 0.5), (1.0, 3.0), (3.5, 4.5)):
        hw = hull_hw((y0 + y1) / 2)
        for sx in (-1, 1):
            mb.box(sx * hw * 0.995, (y0 + y1) / 2, 0.15,
                   0.05, y1 - y0, 0.08, 'collect')
    # bridge wings + supports. HQ2A fix #2: the cabin is OFFSET (centre
    # x=0.85, sides -0.45/+2.15), not centred — the old symmetric wings
    # were buried starboard and floating 0.8 port. Wings now protrude
    # 0.58 from their own cabin side (inner face 0.02 inside); struts
    # stand on the deck under each wing (top 0.01 into the wing).
    for (wx, sx_) in ((2.43, 2.30), (-0.73, -0.85)):
        mb.box(wx, -1.0, 3.10, 0.60, 0.70, 0.08, 'shell')
        mb.strut((sx_, -1.0, 3.13), (sx_, -1.0, 2.00), 0.04, 6, 'corroded')
    # funnel ladder rungs (funnel surface x=-0.85; rung centred -0.84 so
    # it is embedded 0.02 and protrudes 0.05 — was -0.80, floating 0.02)
    for rz in (2.30, 2.60, 2.90, 3.20):
        mb.box(-0.84, 2.60, rz, 0.06, 0.20, 0.05, 'rubber')
    # masthead lens on the mast top (below the Radar bar)
    mb.box(0.0, -3.68, 3.55, 0.08, 0.06, 0.10, 'lens')
    # extra deck crates + rope coils
    mb.box(-1.5, 0.5, 2.15, 0.60, 0.60, 0.50, 'shell_dark')
    mb.box(1.5, -1.0, 2.15, 0.50, 0.50, 0.40, 'collect')
    mb.torus_arc(-1.6, 3.9, 2.12, 0.22, 0.06, 360, 12, 6, 'rubber')
    mb.torus_arc(1.7, -2.5, 2.12, 0.20, 0.05, 360, 12, 6, 'rubber')
    hq_obj, n = mb.build('hq', proc)
    # HQ2A: bevel 0.01 (0.02 collapsed thin 0.05 boxes into zero-area
    # faces -> shade_smooth_by_angle crashed on a zero-length normal)
    t = J.finish(hq_obj, bevel_width=0.01, bevel_segments=2)
    print('GROUP hq base=%d finished=%d' % (n, t))
    groups.append(hq_obj)

    body = J.join_objects(groups, 'Body')
    objs = [body]

    # ---------- Radar ----------
    mb = J.MB()
    mb.box(0, 0, 0, 1.7, 0.20, 0.12, 'shell')
    mb.box(0, 0, 0, 0.28, 0.28, 0.22, 'rubber')
    mb.box(0.78, 0, 0, 0.16, 0.24, 0.16, 'signal')
    mb.box(-0.78, 0, 0, 0.16, 0.24, 0.16, 'signal')
    mb.box(0, 0, -0.18, 0.12, 0.12, 0.24, 'corroded')
    # HQ2A: centre hub around the mast + 'collect' stripe on the bar top
    mb.cyl(0, 0, -0.02, 0.14, 0.14, 0.20, 12, 'corroded')
    mb.box(0, 0, 0.075, 1.50, 0.06, 0.03, 'collect')
    radar, n1 = mb.build('Radar', proc)
    t1 = J.finish(radar, bevel_width=0.015, bevel_segments=2, subdiv=1)
    print('Radar base=%d finished=%d' % (n1, t1))
    radar.location = (0.0, -3.6, 3.42)
    objs.append(radar)

    dock = J.add_empty('Dock', (0.0, 4.0, 2.05))
    signal = J.add_empty('Signal', (0.0, -4.85, 2.45))
    objs += [dock, signal]
    # HQ2A: collection + rig stamps
    J.organize_asset(ID, objs, {
        'Radar': {'rig_pivot_blender': [0.0, -3.6, 3.42],
                  'rig_pivot_unity': [0.0, 3.42, 3.6],
                  'rig_axis_unity': 'Y', 'rig_range_deg': 360.0,
                  'rig_clearance_m': 0.85},
        'Body': {'hq_pass': '2A'}})
    sockets = {'Dock': (0.0, 4.0, 2.05), 'Signal': (0.0, -4.85, 2.45),
               'Radar_axis': (0.0, -3.6, 3.42)}
    return objs, sockets, proc


def finish_and_bake(objs, proc):
    body, radar = objs[0], objs[1]
    J.smart_uv(body)
    J.smart_uv(radar)
    tex_body = J.bake_object(body, TEXTURES, ID + '_Body', 2048, samples=16)
    tex_radar = J.bake_object(radar, TEXTURES, ID + '_Radar', 1024, samples=16)
    pbr_body = J.make_pbr_material('PBR_' + ID + '_Body', tex_body)
    pbr_radar = J.make_pbr_material('PBR_' + ID + '_Radar', tex_radar)
    J.finalize_materials(body, pbr_body, proc)
    J.finalize_materials(radar, pbr_radar, proc)
    body.data.calc_loop_triangles()
    radar.data.calc_loop_triangles()
    return {'Body': len(body.data.loop_triangles),
            'Radar': len(radar.data.loop_triangles),
            'textures': {'Body': tex_body, 'Radar': tex_radar}}


def lod1_from(objs, ratio=0.35):
    out = []
    for o in objs:
        if o.type != 'MESH':
            out.append(o)
            continue
        name = o.name
        dup = o.copy()
        dup.data = o.data.copy()
        bpy.context.collection.objects.link(dup)
        mod = dup.modifiers.new('dec', 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = ratio
        bpy.context.view_layer.objects.active = dup
        bpy.ops.object.modifier_apply(modifier=mod.name)
        dup.data.update()
        dup.data.calc_loop_triangles()
        bpy.data.objects.remove(o, do_unlink=True)
        dup.name = name
        dup.data.name = name
        out.append(dup)
    return out


def main():
    objs, sockets, proc = build()
    res = finish_and_bake(objs, proc)
    mn, mx = J.bbox_of(objs)
    dims = [round(mx[i] - mn[i], 3) for i in range(3)]
    tris0 = res['Body'] + res['Radar']
    print('LOD0 tris=%d dims=%s z=[%.2f, %.2f]' % (tris0, dims, mn[2], mx[2]))
    blend = os.path.join(HERE, ID + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    fbx0 = os.path.join(EXPORT, ID + '.fbx')
    J.export_fbx(fbx0, objs)
    views = J.eevee_views(PREVIEW, objs, ID, ground_z=-0.60)

    bpy.ops.object.select_all(action='DESELECT')
    lod1_objs = lod1_from(objs)
    t1 = sum(len(o.data.loop_triangles) for o in lod1_objs if o.type == 'MESH')
    mn1, mx1 = J.bbox_of(lod1_objs)
    dims1 = [round(mx1[i] - mn1[i], 3) for i in range(3)]
    print('LOD1 tris=%d dims=%s (%.1f%% of LOD0)' % (t1, dims1, 100.0 * t1 / tris0))
    assert t1 <= 0.40 * tris0, 'LOD1 over 40% of LOD0'
    fbx1 = os.path.join(EXPORT, ID + '_LOD1.fbx')
    J.export_fbx(fbx1, lod1_objs)

    spec = {
        'id': ID, 'target_dims': TARGET, 'tri_target': TRI_TARGET,
        'lod0': {'tris': tris0, 'dims': dims, 'z_range': [round(mn[2], 3), round(mx[2], 3)],
                 'fbx': fbx0, 'per_part': res},
        'lod1': {'tris': t1, 'dims': dims1, 'fbx': fbx1},
        'sockets_blender': sockets,
        'sockets_unity': {k: list(J.unity_pos(v)) for k, v in sockets.items()},
        'materials': ['PBR_' + ID + '_Body', 'PBR_' + ID + '_Radar', 'Team'],
        'textures': res['textures'],
        'parts': ['Body', 'Radar', 'Dock', 'Signal'],
        'hq_pass': '2A',
        'rig': {'moving_parts': [
            {'part': 'Radar', 'pivot_blender': [0.0, -3.6, 3.42],
             'pivot_unity': [0.0, 3.42, 3.6], 'axis_unity': 'Y',
             'range_deg': 360.0, 'clearance_m': 0.85,
             'note': 'bar + hub rotate about the mast top; keep 0.85 m '
                     'clear around the axis'}],
                'note': 'Body is static; Radar rotates about Unity +Y'},
        'preview_views': views,
        'tool': 'Blender 4.2.16 LTS (headless, bpy) + Cycles bake + Eevee',
    }
    with open(os.path.join(ROOT, 'spec.json'), 'w') as f:
        json.dump(spec, f, indent=2)
    print('SPEC written')


main()
