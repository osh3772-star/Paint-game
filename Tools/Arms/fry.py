"""The buddy: a chubby drop of ink with fins, a fluke and a curl. run.ps1 fry.py [--dry] [--look]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

C = np.array([0, 200., 0]); R = 168.; FACE = unit([0, -.10, 1])


def plump(x, y, z):
    h = (y - C[1]) / R; k = 1 - .20 * max(0, h) ** 2 + .05 * max(0, -h); return (x * 1.07 * k, C[1] + (y - C[1]) * (1.10 if h > 0 else .90), z * k)


def on(d, lift=0):
    d = unit(d); p = np.array(plump(*(C + R * d))); e = 1e-3; u, v, w = frame(d); a = np.array(plump(*(C + R * unit(d + u * e)))) - p; b = np.array(plump(*(C + R * unit(d + v * e)))) - p; n = unit(np.cross(a, b)); n = n if np.dot(n, d) > 0 else -n
    return p + n * lift, n


def patch(p, d, size, sw, lift=0, turn=0, n=16, m=8):
    """Flattened ellipsoid sitting on the skin: size is width, height, thickness."""
    at, w = on(d, lift); up = unit(np.array([sin(turn), cos(turn), 0]) - w * np.dot([sin(turn), cos(turn), 0], w)); r = np.cross(up, w)
    p.ball((0, 0, 0), 1, sw, n, m, axis=(0, 0, 1), warp=lambda x, y, z: tuple(at + r * x * size[0] + up * y * size[1] + w * z * size[2]))


def buddy():
    t = Tool('Smallfry'); b = t.part('Body')
    b.ball(C, R, lambda c: 'belly' if np.dot(unit(c - C), FACE) > cos(radians(60)) else 'dyepale', 32, 18, axis=FACE, warp=plump)
    for s in (-1, 1):
        e = (s * .40, .10, .90); patch(b, e, (37, 49, 17), 'eye', -3, 0, 22, 10)
        patch(b, (s * .395, .015, .92), (24, 20, 9), 'dye', 6.5, 0, 18, 8); patch(b, (s * .40 - .055, .215, .90), (13.5, 15.5, 7), 'white', 9.5, .2, 14, 8); patch(b, (s * .40 + .075, .02, .90), (6.5, 7, 5), 'white', 12, 0, 10, 6)
        patch(b, (s * .66, -.17, .73), (27, 17, 5), 'blush', -1.5, 0, 18, 6)
        for d, r in (((s * .55, .62, -.42), 26), ((s * .74, .36, -.52), 18), ((s * .42, .50, -.74), 15)): patch(b, d, (r, r, 5), 'dye', -1.4, 0, 14, 6)
        f = t.part('Fin_R' if s > 0 else 'Fin_L', (s * 158, 188, 4)); f.tube([(s * 140, 190, 8), (s * 192, 180, 2), (s * 236, 192, -20), (s * 262, 218, -44)], [26, 40, 33, 9], 'dye', 14, 5, .40, up=(0, 1, 0))
    patch(b, (0, -.115, 1), (21, 17, 8), 'mouth', -2.5, 0, 18, 8); patch(b, (0, -.165, 1), (13, 8.5, 6), 'blush', 1.2, 0, 12, 6)
    for s in (-1, 1): p, n = on((s * .125, -.055, 1), 0); q, _ = on((0, -.075, 1), 1); m, _ = on((s * .07, -.092, 1), 1); b.tube([p, m, q], [4, 5, 4.4], 'eye', 8, 5)
    k = t.part('Tail', (0, 118, -138)); k.tube([(0, 118, -112), (0, 118, -170), (0, 146, -222), (0, 184, -246)], [66, 45, 29, 24], 'dyepale', 18, 5)
    for s in (-1, 1): k.tube([(0, 176, -242), (s * 44, 212, -262), (s * 88, 238, -262), (s * 124, 238, -236)], [20, 34, 31, 8], 'dye', 14, 5, .40, up=(0, .75, .66))
    c = t.part('Crest', (0, 366, -14)); c.tube([(0, 352, -14), (0, 400, -30), (0, 446, -22), (0, 466, 14), (0, 446, 42), (0, 424, 34)], [47, 38, 29, 20, 13, 6], 'dye', 16, 6)
    for s in (-1, 1): c.tube([(s * 14, 360, -18), (s * 46, 392, -30), (s * 72, 400, -22)], [26, 19, 6], 'dye', 12, 5)
    return t


def skin(tool, obs):
    """One surface on the five bones the game turns."""
    c = bpy.context; order = ['Body', 'Fin_L', 'Fin_R', 'Tail', 'Crest']; head = {p.name: out(p.origin)[0] for p in tool.parts.values()}; head['Body'] = out(C)[0]
    for ob in obs:
        c.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='n'); ob.vertex_groups.new(name=ob.name).add(list(range(len(ob.data.vertices))), 1, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    body = next(ob for ob in obs if ob.name == 'Body'); c.view_layer.objects.active = body; bpy.ops.object.transform_apply(location=True); bpy.ops.object.join(); body.name = 'SmallfrySurface'
    data = bpy.data.armatures.new('Skeleton'); rig = bpy.data.objects.new('Rig', data); c.scene.collection.objects.link(rig); c.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n in order:
        e = data.edit_bones.new(n); e.head = head[n]; e.tail = Vector(head[n]) + Vector((0, 0, .074)); e.parent = data.edit_bones['Body'] if n != 'Body' else None
    bpy.ops.object.mode_set(mode='OBJECT'); body.modifiers.new('Pose', 'ARMATURE').object = rig; body.parent = rig; body.select_set(True); rig.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(cast / 'Smallfry.fbx'), use_selection=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', bake_anim=False, add_leaf_bones=False, colors_type='LINEAR', prioritize_active_color=True, mesh_smooth_type='FACE', use_mesh_modifiers=False)


if __name__ == '__main__':
    clear(); tool = buddy(); obs = finish(tool, False)
    if '--look' in sys.argv: preview('Smallfry', obs, front=True)
    if '--dry' not in sys.argv: skin(tool, obs)
