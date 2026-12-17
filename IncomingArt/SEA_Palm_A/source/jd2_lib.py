"""JellyDrift high-quality pipeline (Blender 4.2 LTS, headless).
Replaces the vertex-colour pipeline: indexed meshes, smooth shading,
bevel + subdivision, procedural PBR materials baked to PNG textures
(albedo / roughness / metallic / normal / emit), Eevee previews.
"""
import bpy
import math
import os
import json
from mathutils import Vector, Matrix

PAL = {
    'shell':    (0.957, 0.973, 0.910),
    'signal':   (0.820, 1.000, 0.282),
    'corroded': (0.208, 0.467, 0.518),
    'collect':  (1.000, 0.808, 0.278),
    'rubber':   (0.094, 0.145, 0.231),
    'white':    (1.0, 1.0, 1.0),
}


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    return sc


# ---------------- procedural PBR materials ----------------
def _noise(nt, scale, detail=3.0):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = 0.7
    return n


def _ramp(nt, c1, c2):
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (*c1, 1.0)
    r.color_ramp.elements[1].color = (*c2, 1.0)
    return r


def _rough_var(nt, bsdf, lo, hi, scale=6.0):
    n = _noise(nt, scale)
    m = nt.nodes.new('ShaderNodeMapRange')
    m.inputs['From Min'].default_value = 0.0
    m.inputs['From Max'].default_value = 1.0
    m.inputs['To Min'].default_value = lo
    m.inputs['To Max'].default_value = hi
    nt.links.new(n.outputs['Fac'], m.inputs['Value'])
    nt.links.new(m.outputs['Result'], bsdf.inputs['Roughness'])


def _bump(nt, bsdf, scale=8.0, strength=0.25, dist=0.02):
    n = _noise(nt, scale)
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = strength
    b.inputs['Distance'].default_value = dist
    nt.links.new(n.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])


def _base_mat(name):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m


def make_proc_materials():
    """Procedural PBR materials keyed by short name."""
    out = {}

    # shell paint: off-white fibreglass with subtle mottling
    m = _base_mat('proc_shell')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n = _noise(nt, 5.0)
    r = _ramp(nt, (0.86, 0.90, 0.80), (1.0, 1.0, 0.96))
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.34, 0.58, 6.0)
    b.inputs['Metallic'].default_value = 0.0
    _bump(nt, b, 10.0, 0.18, 0.01)
    out['shell'] = m

    # shell_dark: darker ceramic (alternate tower layers, plinth, seams)
    m = _base_mat('proc_shell_dark')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n = _noise(nt, 5.0)
    r = _ramp(nt, (0.52, 0.60, 0.50), (0.74, 0.80, 0.70))
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.40, 0.58, 6.0)
    b.inputs['Metallic'].default_value = 0.0
    _bump(nt, b, 10.0, 0.12, 0.01)
    out['shell_dark'] = m

    # signal paint: bright lime, glossier
    m = _base_mat('proc_signal')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n = _noise(nt, 7.0)
    r = _ramp(nt, (0.72, 0.95, 0.20), (0.88, 1.0, 0.36))
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.28, 0.42, 7.0)
    b.inputs['Metallic'].default_value = 0.05
    _bump(nt, b, 12.0, 0.10, 0.01)
    out['signal'] = m

    # corroded teal metal: teal base + rust patches, rough, metallic
    m = _base_mat('proc_corroded')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n1 = _noise(nt, 4.0)
    r1 = _ramp(nt, (0.16, 0.40, 0.45), (0.26, 0.53, 0.58))
    nt.links.new(n1.outputs['Fac'], r1.inputs['Fac'])
    n2 = _noise(nt, 2.2, 4.0)
    r2 = _ramp(nt, (0.0, 0.0, 0.0), (1.0, 1.0, 1.0))
    r2.color_ramp.elements[0].position = 0.48
    r2.color_ramp.elements[1].position = 0.70
    nt.links.new(n2.outputs['Fac'], r2.inputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MIX'
    mix.inputs[1].default_value = (0.42, 0.26, 0.14, 1.0)  # rust
    nt.links.new(r1.outputs['Color'], mix.inputs[2])
    nt.links.new(r2.outputs['Color'], mix.inputs[0])
    nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.55, 0.92, 4.0)
    mm = nt.nodes.new('ShaderNodeMapRange')
    mm.inputs['From Min'].default_value = 0.0
    mm.inputs['From Max'].default_value = 1.0
    mm.inputs['To Min'].default_value = 0.85
    mm.inputs['To Max'].default_value = 0.15
    nt.links.new(n2.outputs['Fac'], mm.inputs['Value'])
    nt.links.new(mm.outputs['Result'], b.inputs['Metallic'])
    _bump(nt, b, 6.0, 0.55, 0.03)
    out['corroded'] = m

    # leaf: deep saturated palm green (HQ2A fix: was pale lime 'signal';
    # darkened again — the first deep-green ramp still baked/rendered
    # pale mint under the bright preview lights)
    m = _base_mat('proc_leaf')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n = _noise(nt, 4.0)
    r = _ramp(nt, (0.06, 0.26, 0.08), (0.14, 0.42, 0.14))
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.50, 0.72, 5.0)
    b.inputs['Metallic'].default_value = 0.0
    _bump(nt, b, 9.0, 0.15, 0.01)
    out['leaf'] = m

    # leaf_tip: yellow-green new growth at frond tips (darkened to match)
    m = _base_mat('proc_leaf_tip')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n = _noise(nt, 4.0)
    r = _ramp(nt, (0.30, 0.46, 0.12), (0.44, 0.60, 0.20))
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.50, 0.70, 5.0)
    b.inputs['Metallic'].default_value = 0.0
    _bump(nt, b, 9.0, 0.12, 0.01)
    out['leaf_tip'] = m

    # bark: warm brown-grey trunk
    m = _base_mat('proc_bark')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n = _noise(nt, 3.5)
    r = _ramp(nt, (0.36, 0.30, 0.24), (0.52, 0.46, 0.38))
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.75, 0.95, 4.0)
    b.inputs['Metallic'].default_value = 0.0
    _bump(nt, b, 6.0, 0.40, 0.025)
    out['bark'] = m

    # dark rubber / gaps
    m = _base_mat('proc_rubber')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n = _noise(nt, 9.0)
    r = _ramp(nt, (0.07, 0.11, 0.18), (0.13, 0.19, 0.29))
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.82, 0.95, 9.0)
    b.inputs['Metallic'].default_value = 0.0
    _bump(nt, b, 14.0, 0.30, 0.015)
    out['rubber'] = m

    # collectible amber: glossy
    m = _base_mat('proc_collect')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    n = _noise(nt, 6.0)
    r = _ramp(nt, (0.95, 0.72, 0.20), (1.0, 0.86, 0.38))
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    _rough_var(nt, b, 0.18, 0.32, 6.0)
    b.inputs['Metallic'].default_value = 0.25
    _bump(nt, b, 12.0, 0.08, 0.01)
    out['collect'] = m

    # lens: bright amber, slight glow
    m = _base_mat('proc_lens')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (1.0, 0.75, 0.15, 1.0)
    b.inputs['Roughness'].default_value = 0.12
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Emission Color'].default_value = (1.0, 0.62, 0.10, 1.0)
    b.inputs['Emission Strength'].default_value = 0.55
    out['lens'] = m

    # team: plain white (the game multiplies its colour)
    m = _base_mat('Team')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (1.0, 1.0, 1.0, 1.0)
    b.inputs['Roughness'].default_value = 0.6
    b.inputs['Metallic'].default_value = 0.0
    out['team'] = m
    return out


# ---------------- indexed mesh builder ----------------
class MB:
    """Indexed triangle builder. Faces carry a material key; vertices are
    welded by position so bevel / subdivision / smooth shading work."""

    def __init__(self):
        self.verts = []
        self.vmap = {}
        self.tris = []  # (i0, i1, i2, mat_key)
        self.cur_mat = 'shell'

    def set_mat(self, name):
        self.cur_mat = name

    def _v(self, p):
        key = (round(float(p[0]), 4), round(float(p[1]), 4), round(float(p[2]), 4))
        i = self.vmap.get(key)
        if i is None:
            i = len(self.verts)
            self.vmap[key] = i
            self.verts.append(key)
        return i

    def tri(self, a, b, c, mat=None):
        ia, ib, ic = self._v(a), self._v(b), self._v(c)
        if ia == ib or ib == ic or ia == ic:
            return  # degenerate
        self.tris.append((ia, ib, ic, mat or self.cur_mat))

    def quad(self, a, b, c, d, mat=None):
        self.tri(a, b, c, mat)
        self.tri(a, c, d, mat)

    def box(self, cx, cy, cz, sx, sy, sz, mat=None, colors=None):
        x0, x1 = cx - sx / 2, cx + sx / 2
        y0, y1 = cy - sy / 2, cy + sy / 2
        z0, z1 = cz - sz / 2, cz + sz / 2
        m = mat or self.cur_mat
        self.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), m)
        self.quad((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0), m)
        self.quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), m)
        self.quad((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), m)
        self.quad((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), m)
        self.quad((x1, y0, z0), (x0, y0, z0), (x0, y0, z1), (x1, y0, z1), m)

    def cyl(self, cx, cy, cz, r_top, r_bot, h, sides, mat=None,
            color_top=None, rot=0.0):
        zt, zb = cz + h / 2, cz - h / 2
        top, bot = [], []
        for i in range(sides):
            a = rot + 2 * math.pi * i / sides
            top.append((cx + r_top * math.cos(a), cy + r_top * math.sin(a), zt))
            bot.append((cx + r_bot * math.cos(a), cy + r_bot * math.sin(a), zb))
        m = mat or self.cur_mat
        for i in range(sides):
            j = (i + 1) % sides
            self.quad(bot[i], bot[j], top[j], top[i], m)
        if r_top > 1e-6:
            for i in range(1, sides - 1):
                self.tri(top[0], top[i], top[i + 1], m)
        if r_bot > 1e-6:
            for i in range(1, sides - 1):
                self.tri(bot[0], bot[i + 1], bot[i], m)

    def cyl_axis(self, center, axis, r, length, sides, mat=None, cap=True):
        c = Vector(center)
        d = Vector(axis).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))
        x = d.cross(up).normalized()
        y = d.cross(x).normalized()
        h = d * (length / 2)
        ring0, ring1 = [], []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            off = x * (math.cos(a) * r) + y * (math.sin(a) * r)
            ring0.append(tuple(c - h + off))
            ring1.append(tuple(c + h + off))
        m = mat or self.cur_mat
        for i in range(sides):
            j = (i + 1) % sides
            self.quad(ring0[i], ring0[j], ring1[j], ring1[i], m)
        if cap:
            for i in range(1, sides - 1):
                self.tri(ring1[0], ring1[i], ring1[i + 1], m)
                self.tri(ring0[0], ring0[i + 1], ring0[i], m)

    def strut(self, p0, p1, r, sides, mat=None, cap=False):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-6:
            return
        z = d.normalized()
        up = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((0, 1, 0))
        x = z.cross(up).normalized()
        y = z.cross(x).normalized()
        ring0, ring1 = [], []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            off = x * (math.cos(a) * r) + y * (math.sin(a) * r)
            ring0.append(tuple(p0 + off))
            ring1.append(tuple(p1 + off))
        m = mat or self.cur_mat
        for i in range(sides):
            j = (i + 1) % sides
            self.quad(ring0[i], ring0[j], ring1[j], ring1[i], m)
        if cap:
            for i in range(1, sides - 1):
                self.tri(ring1[0], ring1[i], ring1[i + 1], m)
                self.tri(ring0[0], ring0[i + 1], ring0[i], m)

    def box_rot(self, center, size, rot, mat=None):
        sx, sy, sz = size
        corners = []
        for dx in (-sx / 2, sx / 2):
            for dy in (-sy / 2, sy / 2):
                for dz in (-sz / 2, sz / 2):
                    corners.append(Vector((dx, dy, dz)))
        from mathutils import Euler
        R = Euler(rot).to_matrix()
        c = Vector(center)
        P = [tuple(c + R @ v) for v in corners]
        idx = {(dx, dy, dz): k for k, (dx, dy, dz) in enumerate(
            [(-1, -1, -1), (-1, -1, 1), (-1, 1, -1), (-1, 1, 1),
             (1, -1, -1), (1, -1, 1), (1, 1, -1), (1, 1, 1)])}

        def V(dx, dy, dz):
            return P[idx[(dx, dy, dz)]]
        m = mat or self.cur_mat
        self.quad(V(-1, -1, 1), V(1, -1, 1), V(1, 1, 1), V(-1, 1, 1), m)
        self.quad(V(-1, 1, -1), V(1, 1, -1), V(1, -1, -1), V(-1, -1, -1), m)
        self.quad(V(1, -1, -1), V(1, 1, -1), V(1, 1, 1), V(1, -1, 1), m)
        self.quad(V(-1, 1, -1), V(-1, -1, -1), V(-1, -1, 1), V(-1, 1, 1), m)
        self.quad(V(-1, 1, -1), V(1, 1, -1), V(1, 1, 1), V(-1, 1, 1), m)
        self.quad(V(1, -1, -1), V(-1, -1, -1), V(-1, -1, 1), V(1, -1, 1), m)

    def loft(self, sections, mat_fn, cap_start=None, cap_end=None, flip=False):
        n = len(sections[0][1])
        for s in range(len(sections) - 1):
            y0, ring0 = sections[s]
            y1, ring1 = sections[s + 1]
            for i in range(n):
                j = (i + 1) % n
                zm = (ring0[i][1] + ring0[j][1] + ring1[i][1] + ring1[j][1]) / 4.0
                col = mat_fn((y0 + y1) / 2, zm, s)
                a = (ring0[i][0], y0, ring0[i][1])
                b = (ring0[j][0], y0, ring0[j][1])
                c = (ring1[j][0], y1, ring1[j][1])
                d = (ring1[i][0], y1, ring1[i][1])
                if flip:
                    self.quad(d, c, b, a, col)
                else:
                    self.quad(a, b, c, d, col)
        for idx, col in enumerate([cap_start, cap_end]):
            if col is None:
                continue
            y, ring = sections[0] if idx == 0 else sections[-1]
            pts = [(x, y, z) for (x, z) in ring]
            cx = sum(p[0] for p in pts) / len(pts)
            cz = sum(p[2] for p in pts) / len(pts)
            cen = (cx, y, cz)
            for i in range(len(pts)):
                j = (i + 1) % len(pts)
                if idx == 0:
                    self.tri(cen, pts[j], pts[i], col)
                else:
                    self.tri(cen, pts[i], pts[j], col)

    def loft_z(self, sections, mat_fn, cap_start=None, cap_end=None):
        """Like loft but along Z: sections are (z, ring), ring = list of (x, y).
        Rings must wind counter-clockwise viewed from +Z for outward normals."""
        n = len(sections[0][1])
        for s in range(len(sections) - 1):
            z0, ring0 = sections[s]
            z1, ring1 = sections[s + 1]
            for i in range(n):
                j = (i + 1) % n
                xm = (ring0[i][0] + ring0[j][0] + ring1[i][0] + ring1[j][0]) / 4.0
                col = mat_fn((z0 + z1) / 2, xm, s)
                a = (ring0[i][0], ring0[i][1], z0)
                b = (ring0[j][0], ring0[j][1], z0)
                c = (ring1[j][0], ring1[j][1], z1)
                d = (ring1[i][0], ring1[i][1], z1)
                self.quad(a, b, c, d, col)
        for idx, col in enumerate([cap_start, cap_end]):
            if col is None:
                continue
            z, ring = sections[0] if idx == 0 else sections[-1]
            pts = [(x, y, z) for (x, y) in ring]
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            cen = (cx, cy, z)
            for i in range(len(pts)):
                j = (i + 1) % len(pts)
                if idx == 0:
                    self.tri(cen, pts[j], pts[i], col)
                else:
                    self.tri(cen, pts[i], pts[j], col)

    def grid(self, nu, nv, pos_fn, mat_fn, thick=0.02, edge_mat=None):
        pts = [[pos_fn(i / (nu - 1), j / (nv - 1)) for j in range(nv)]
               for i in range(nu)]
        for i in range(nu - 1):
            for j in range(nv - 1):
                a, b = pts[i][j], pts[i + 1][j]
                c, d = pts[i + 1][j + 1], pts[i][j + 1]
                m = mat_fn(i / (nu - 1), j / (nv - 1))
                self.quad(a, b, c, d, m)
                ab = (a[0], a[1], a[2] - thick)
                bb = (b[0], b[1], b[2] - thick)
                cb = (c[0], c[1], c[2] - thick)
                db = (d[0], d[1], d[2] - thick)
                self.quad(db, cb, bb, ab, mat_fn(i / (nu - 1), j / (nv - 1)))
        border = []
        for j in range(nv):
            border.append(pts[0][j])
        for i in range(1, nu):
            border.append(pts[i][nv - 1])
        for j in range(nv - 2, -1, -1):
            border.append(pts[nu - 1][j])
        for i in range(nu - 2, 0, -1):
            border.append(pts[i][0])
        em = edge_mat or self.cur_mat
        for k in range(len(border)):
            p0 = border[k]
            q0 = border[(k + 1) % len(border)]
            p1 = (p0[0], p0[1], p0[2] - thick)
            q1 = (q0[0], q0[1], q0[2] - thick)
            self.quad(p0, q0, q1, p1, em)

    def torus_arc(self, cx, cy, cz, radius, tube, arc_deg, arc_segs,
                  tube_sides, mat=None, start_deg=0.0):
        m = mat or self.cur_mat
        for i in range(arc_segs):
            a0 = math.radians(start_deg + arc_deg * i / arc_segs)
            a1 = math.radians(start_deg + arc_deg * (i + 1) / arc_segs)

            def P(a, b):
                return (cx + (radius + tube * math.cos(b)) * math.cos(a),
                        cy + (radius + tube * math.cos(b)) * math.sin(a),
                        cz + tube * math.sin(b))
            for j in range(tube_sides):
                b0 = 2 * math.pi * j / tube_sides
                b1 = 2 * math.pi * (j + 1) / tube_sides
                self.quad(P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1), m)

    def strip(self, cx, cy, cz, sx, sy, sz, mat=None):
        self.box(cx, cy, cz, sx, sy, sz, mat)

    def grill(self, cx, cy, cz, width, height, n, mat=None, facing='y'):
        m = mat or self.cur_mat
        for i in range(n):
            z = cz - height / 2 + (i + 0.5) * height / n
            if facing == 'y':
                self.box(cx, cy, z, width, 0.05, 0.05, m)
            else:
                self.box(cx, cy, z, 0.05, width, 0.05, m)

    def handle(self, cx, cy, cz, w, mat=None):
        m = mat or self.cur_mat
        self.box(cx - w / 2, cy, cz, 0.05, 0.12, 0.05, m)
        self.box(cx + w / 2, cy, cz, 0.05, 0.12, 0.05, m)
        self.box(cx, cy + 0.06, cz, w + 0.05, 0.05, 0.05, m)

    def build(self, name, proc_mats):
        """Create the mesh object with per-face material slots."""
        mats = []
        for t in self.tris:
            if t[3] not in mats:
                mats.append(t[3])
        faces = [(t[0], t[1], t[2]) for t in self.tris]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(list(self.verts), [], faces)
        mesh.update()
        for mk in mats:
            key = 'team' if mk == 'team' else mk
            mesh.materials.append(proc_mats[key])
        for k, poly in enumerate(mesh.polygons):
            poly.material_index = mats.index(self.tris[k][3])
            poly.use_smooth = True
        mesh.validate()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj, len(self.tris)


def shade_smooth_by_angle(obj, angle=0.6):
    """All faces smooth; edges sharper than `angle` are marked sharp."""
    import bmesh
    me = obj.data
    for p in me.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.edges.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces) == 2:
            n0 = e.link_faces[0].normal
            n1 = e.link_faces[1].normal
            if n0.length > 1e-6 and n1.length > 1e-6:
                e.smooth = n0.angle(n1) < angle
            else:
                e.smooth = False
        else:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()


def finish(obj, bevel_width=0.0, bevel_segments=2, subdiv=0, sharp_angle=0.6):
    """Bevel (holding loops) -> subdivision -> smooth-by-angle.
    Returns the triangle count after modifiers."""
    if bevel_width > 0:
        mod = obj.modifiers.new('bev', 'BEVEL')
        mod.width = bevel_width
        mod.segments = bevel_segments
        mod.limit_method = 'ANGLE'
        mod.angle_limit = sharp_angle
        mod.harden_normals = True
        bpy.context.view_layer.objects.active = obj
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception as ex:
            print('BEVEL skipped on %s: %s' % (obj.name, ex))
            obj.modifiers.remove(mod)
    if subdiv > 0:
        mod = obj.modifiers.new('sub', 'SUBSURF')
        mod.subdivision_type = 'CATMULL_CLARK'
        mod.levels = subdiv
        mod.render_levels = subdiv
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    shade_smooth_by_angle(obj, sharp_angle)
    obj.data.update()
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def join_objects(objs, name):
    """Join mesh objects into one named object (materials unified)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = name
    joined.data.name = name
    return joined


def smart_uv(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.1519, island_margin=0.03,
                             area_weight=0.0)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')


# ---------------- baking ----------------
def _bake_image(name, size, non_color=False):
    img = bpy.data.images.new(name, size, size, alpha=False,
                              float_buffer=False)
    if non_color:
        img.colorspace_settings.name = 'Non-Color'
    return img


def _attach_bake_target(mat, img):
    nt = mat.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.nodes.active = tex
    return tex


def bake_object(obj, texdir, stem, size, samples=16):
    """Bake albedo/rough/metal/normal/emit PNGs for one object.
    Returns {kind: filepath}."""
    os.makedirs(texdir, exist_ok=True)
    mats = [s.material for s in obj.material_slots if s.material]
    proc = [m for m in mats if m.name != 'Team']
    kinds = {}
    images = {
        'albedo': _bake_image(stem + '_albedo', size),
        'rough': _bake_image(stem + '_rough', size, non_color=True),
        'metal': _bake_image(stem + '_metal', size, non_color=True),
        'normal': _bake_image(stem + '_normal', size, non_color=True),
        'emit': _bake_image(stem + '_emit', size),
    }
    targets = {}
    for m in proc:
        targets[m.name] = {}
        for kind, img in images.items():
            targets[m.name][kind] = _attach_bake_target(m, img)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    def run(kind, btype, filt=None):
        for m in proc:
            for k2, node in targets[m.name].items():
                node.image = images[kind] if k2 == kind else images[k2]
                # only the target kind's node must be active
                m.node_tree.nodes.active = targets[m.name][kind]
        if filt is not None:
            bpy.ops.object.bake(type=btype, pass_filter=filt, margin=8,
                                use_clear=True)
        else:
            bpy.ops.object.bake(type=btype, margin=8, use_clear=True)
        img = images[kind]
        p = os.path.join(texdir, stem + '_' + kind + '.png')
        img.filepath_raw = p
        img.file_format = 'PNG'
        img.save()
        kinds[kind] = p
        print('BAKED %s -> %s' % (kind, p))

    run('albedo', 'DIFFUSE', {'COLOR'})
    run('rough', 'ROUGHNESS')
    run('normal', 'NORMAL')
    # metallic via EMIT swap: feed the metallic factor into emission
    saved = []
    for m in proc:
        nt = m.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        if bsdf is None:
            continue
        inp = bsdf.inputs['Metallic']
        if inp.links:
            src = inp.links[0].from_socket
        else:
            v = nt.nodes.new('ShaderNodeValue')
            v.outputs[0].default_value = inp.default_value
            src = v.outputs[0]
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(src, em.inputs['Color'])
        out = nt.nodes.get('Material Output')
        old_sock = None
        if out.inputs['Surface'].links:
            old_sock = out.inputs['Surface'].links[0].from_socket
            nt.links.remove(out.inputs['Surface'].links[0])
        nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
        saved.append((nt, out, old_sock))
    run('metal', 'EMIT')
    for nt, out, old_sock in saved:
        for link in list(out.inputs['Surface'].links):
            nt.links.remove(link)
        if old_sock is not None:
            nt.links.new(old_sock, out.inputs['Surface'])
    run('emit', 'EMIT')
    # remove the bake-target image nodes again
    for m in proc:
        nt = m.node_tree
        for node in [n for n in nt.nodes if n.type == 'TEX_IMAGE']:
            nt.nodes.remove(node)
    return kinds


def make_pbr_material(name, tex):
    """Final export material from baked textures."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']

    def img_node(path, non_color=False):
        im = bpy.data.images.load(path)
        if non_color:
            im.colorspace_settings.name = 'Non-Color'
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = im
        return n

    a = img_node(tex['albedo'])
    nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    r = img_node(tex['rough'], non_color=True)
    nt.links.new(r.outputs['Color'], b.inputs['Roughness'])
    mt = img_node(tex['metal'], non_color=True)
    nt.links.new(mt.outputs['Color'], b.inputs['Metallic'])
    nm = img_node(tex['normal'], non_color=True)
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nm.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], b.inputs['Normal'])
    e = img_node(tex['emit'])
    nt.links.new(e.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.0
    return m


def finalize_materials(obj, pbr_mat, proc_mats):
    """Replace every non-Team slot with the baked PBR material."""
    for slot in obj.material_slots:
        if slot.material is not None and slot.material.name == 'Team':
            continue
        slot.material = pbr_mat


def add_empty(name, loc):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'
    e.empty_display_size = 0.35
    e.location = loc
    bpy.context.collection.objects.link(e)
    return e


def bbox_of(objs):
    bpy.context.view_layer.update()
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for o in objs:
        if o.type != 'MESH':
            continue
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
    return mn, mx


def export_fbx(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=True, use_triangles=True,
        bake_anim=False, add_leaf_bones=False, colors_type='LINEAR',
        mesh_smooth_type='FACE', path_mode='AUTO')


def _look_at(cam, target, loc):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def eevee_views(outdir, objs, stem, ground_z):
    """Eevee renders with a 3-point light rig + shadow catcher.
    Returns dict of view -> filepath (transparent PNG)."""
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.use_soft_shadows = True
    sc.eevee.taa_render_samples = 64
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.world = bpy.data.worlds.new('prev_world')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.62, 0.72, 1.0)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    mn, mx = bbox_of(objs)
    c = [(mn[i] + mx[i]) / 2 for i in range(3)]
    s = [mx[i] - mn[i] for i in range(3)]
    D = max(s) * 2.2 + 1.0
    # lights
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.9, 0.15, -0.6)
    sc.collection.objects.link(sun)
    key = bpy.data.objects.new('key', bpy.data.lights.new('key', 'AREA'))
    key.data.energy = 900.0
    key.data.shape = 'DISK'
    key.data.size = 6.0
    key.location = (c[0] - 6, c[1] - 8, c[2] + 7)
    key.rotation_euler = (0.7, 0.1, 0.5)
    sc.collection.objects.link(key)
    rim = bpy.data.objects.new('rim', bpy.data.lights.new('rim', 'AREA'))
    rim.data.energy = 600.0
    rim.data.shape = 'DISK'
    rim.data.size = 5.0
    rim.location = (c[0] + 7, c[1] + 7, c[2] + 5)
    rim.rotation_euler = (1.0, 0.1, -2.2)
    sc.collection.objects.link(rim)
    # shadow catcher
    bpy.ops.mesh.primitive_plane_add(size=max(s) * 3.0, location=(c[0], c[1], ground_z))
    catcher = bpy.context.active_object
    catcher.name = 'shadow_catcher'
    catcher.is_shadow_catcher = True
    cam_data = bpy.data.cameras.new('prev_cam')
    cam_data.type = 'ORTHO'
    cam_data.clip_end = 200.0
    cam = bpy.data.objects.new('prev_cam', cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    views = {}

    def shot(tag, loc, scale, rx, ry):
        cam_data.ortho_scale = scale
        _look_at(cam, c, loc)
        sc.render.resolution_x, sc.render.resolution_y = rx, ry
        p = os.path.join(outdir, stem + '_' + tag + '.png')
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        views[tag] = p

    shot('front', (c[0], c[1] - D, c[2]), max(s[0], s[2]) * 1.3, 400, 400)
    shot('side', (c[0] + D, c[1], c[2]), max(s[1], s[2]) * 1.3, 400, 400)
    shot('rear34', (c[0] + D * 0.7, c[1] + D * 0.7, c[2] + max(s) * 0.45),
         max(s) * 1.55, 400, 400)
    shot('thumb', (c[0], c[1] - D, c[2]), max(s[0], s[2]) * 1.3, 96, 96)
    return views




def organize_asset(asset_id, objs, rig):
    """HQ2A: move the LOD0 objects into a collection named after the asset
    and stamp rigging custom properties on the moving parts.
    Call at the end of build(), before baking. FBX export, Eevee previews
    and LOD1 decimation all select objects explicitly, so collections do
    not change any output; they only keep the .blend tidy for rigging."""
    coll = bpy.data.collections.new(asset_id)
    bpy.context.scene.collection.children.link(coll)
    sc_coll = bpy.context.scene.collection
    for o in objs:
        if o.name in sc_coll.objects:
            sc_coll.objects.unlink(o)
        coll.objects.link(o)
        for k, v in rig.get(o.name, {}).items():
            o[k] = v
    return coll

def unity_pos(blender_xyz):
    x, y, z = blender_xyz
    return (round(x, 3), round(z, 3), round(-y, 3))
