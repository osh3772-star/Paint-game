# JellyDrift v2 — ARN_Garden_A full redesign (7.60 x 5.60 x 7.00 m, target ~30,000 tri)
# Night greenhouse side wing: glasshouse loft, leaf-vein trusses, lit windows, planters.
#
# 이름 규칙: L = -X쪽, R = +X쪽, F = 앞(-Y, 문쪽), B = 뒤(+Y). 예) DoorLeaf_L = 왼쪽 문짝.
# 움직이는 부품(COL_Parts, 원점=피벗):
#   DoorLeaf_L / DoorLeaf_R — 이중문(문짝+유리+손잡이 결합). 경첩 회전, 축=Blender Z(Unity Y),
#     원점=경첩선(x=∓0.72, y=-2.86). L 잎은 +X로, R 잎은 -X로 열림.
# 고정: Body(글라스하우스), Base(콘크리트 플린스), 트러스, 창, 화단, 홈통, 벤트.
# 화단은 플린스 상면(z=1.2) 위에 앉힘(예전엔 플린스 안에 묻혀 안 보였음).
# 잎은 줄기에 닿게 배치(링 반경 축소+잎 확대). 걸이 화단 체인은 지붕 경사면까지 연장.
import sys, os, math, json
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2 as J

MID = 'ARN_Garden_A'

def glass_profile():
    """Closed loop in X-Z: base walls to z=3.2, pitched roof to ridge z=7.0."""
    return [(-3.8, 1.2), (-3.8, 3.2), (0.0, 7.0), (3.8, 3.2), (3.8, 1.2)]  # closed loop wraps to start

def build_garden(m):
    moving = {}
    S = lambda sx: 'L' if sx < 0 else 'R'
    FB = lambda sy: 'F' if sy < 0 else 'B'
    # ---- concrete base (to z=1.2) ----
    J.box('Base', (0, 0, 0.6), (7.6, 5.6, 1.2), m['Concrete'], bevel=0.02)
    for sy in (-1, 1):
        for i, x in enumerate((-2.5, 0.0, 2.5)):
            J.box('BasePanel_%s_%d' % (FB(sy), i), (x, sy * 2.82, 0.6), (2.1, 0.08, 0.9),
                  m['Shell'], bevel=0.015)
    for sx in (-1, 1):
        for sy in (-1, 1):
            J.box('BaseCol_%s_%s' % (S(sx), FB(sy)), (sx * 3.66, sy * 2.66, 0.6), (0.30, 0.30, 1.2),
                  m['Rubber'], bevel=0.03)
    # ---- glasshouse loft (pitched glass volume) ----
    prof = glass_profile()
    stations = [[(x, y, z) for (x, z) in prof] for y in (-2.8, -1.4, 0.0, 1.4, 2.8)]
    J.loft('Body', stations, m['Glass'])
    # ---- leaf-vein trusses: main ribs + diagonal veins + purlins (tubes) ----
    def roof_pt(fx):
        # point on the roof slope for |x|=fx (eave 3.8@3.2 -> ridge 0@7.0)
        return 3.2 + (3.8 - abs(fx)) / 3.8 * 3.8
    for sy in (-1, 1):
        for i, fx in enumerate((-2.9, -1.45, 0.0, 1.45, 2.9)):
            z0 = roof_pt(fx)
            J.tube('TrussRib_%s_%d' % (FB(sy), i),
                   [(fx, sy * 2.80, 3.15), (fx * 0.55, sy * 2.80, (z0 + 7.0) / 2), (0, sy * 2.80, 7.02)],
                   0.06, m['Steel'], bevel_seg=6)
            # diagonal leaf veins branching off the main rib
            for vi, (fy, fz) in enumerate(((-1.4, 4.6), (1.4, 4.6), (-2.2, 3.9))):
                J.tube('TrussVein_%s_%d_%d' % (FB(sy), i, vi),
                       [(fx * 0.55, sy * 2.80, (z0 + 7.0) / 2),
                        (fx * 0.55 + fy * 0.45, sy * 2.80, fz),
                        (fx * 0.55 + fy * 0.8, sy * 2.80, fz - 0.55)],
                       0.03, m['Teal'], bevel_seg=6)
    # purlins along Y on both slopes
    for i, fx in enumerate((-2.9, -1.45, 1.45, 2.9)):
        z = roof_pt(fx)
        for sx in (-1, 1):
            J.tube('Purlin_%d_%s' % (i, S(sx)),
                   [(sx * abs(fx), -2.8, z + 0.05), (sx * abs(fx), 0, z + 0.05), (sx * abs(fx), 2.8, z + 0.05)],
                   0.05, m['Teal'], bevel_seg=6)
    # ridge cap + vents + finials
    J.tube('RidgeCap', [(0, -2.85, 7.02), (0, 0, 7.06), (0, 2.85, 7.02)], 0.12, m['Teal'], bevel_seg=8)
    for i, y in enumerate((-1.9, 0.0, 1.9)):
        J.box('RidgeVent_%d' % i, (0, y, 7.08), (0.5, 0.7, 0.18), m['Steel'], bevel=0.02)
        for s in range(3):
            J.box('RidgeVentSlat_%d_%d' % (i, s), (0, y - 0.2 + s * 0.2, 7.19), (0.55, 0.08, 0.04),
                  m['Rubber'])
    for y, tag in ((-2.68, 'F'), (2.68, 'B')):
        J.sphere('Finial_%s' % tag, (0, y, 7.18), 0.12, m['Gold'], seg=20, rings=12)
        J.cone('FinialSpike_%s' % tag, (0, y, 7.26), 0.05, 0.01, 0.12, m['Gold'], verts=12)
    # ---- mullions: vertical + horizontal on front/back gables and side walls ----
    for sy in (-1, 1):
        for i, x in enumerate((-2.85, -1.45, 0.0, 1.45, 2.85)):
            J.box('MullionV_%s_%d' % (FB(sy), i), (x, sy * 2.80, 2.2), (0.07, 0.08, 2.0),
                  m['Steel'], bevel=0.01)
        for z, tag in ((1.9, 'Low'), (2.7, 'High')):
            J.box('MullionH_%s_%s' % (FB(sy), tag), (0, sy * 2.80, z), (7.4, 0.08, 0.07),
                  m['Steel'], bevel=0.01)
        # gable diagonal mullions following the roof slope
        for sx in (-1, 1):
            J.tube('GableMull_%s_%s' % (FB(sy), S(sx)),
                   [(sx * 3.7, sy * 2.80, 3.25), (sx * 1.9, sy * 2.80, 5.05), (0, sy * 2.80, 6.95)],
                   0.045, m['Steel'], bevel_seg=6)
    for sx in (-1, 1):
        for i, y in enumerate((-1.9, 0.0, 1.9)):
            J.box('SideMullionV_%s_%d' % (S(sx), i), (sx * 3.84, y, 2.2), (0.08, 0.07, 2.0),
                  m['Steel'], bevel=0.01)
        for z, tag in ((1.9, 'Low'), (2.7, 'High')):
            J.box('SideMullionH_%s_%s' % (S(sx), tag), (sx * 3.84, 0, z), (0.08, 5.4, 0.07),
                  m['Steel'], bevel=0.01)
    # ---- windows: mostly opaque teal glass, 4 bright lit ones ----
    lit_spots = {(-1, -1.45), (-1, 1.45), (1, -1.45), (1, 1.45)}
    for sy in (-1, 1):
        for i, x in enumerate((-2.5, -1.45, 0.0, 1.45, 2.5)):
            lit = (sy, x) in lit_spots
            mat = m['GlassLit'] if lit else m['Glass']
            nm = ('LitWindow_%s_%d' % (FB(sy), i)) if lit else ('Window_%s_%d' % (FB(sy), i))
            J.box(nm, (x, sy * 2.82, 2.35), (0.95, 0.08, 1.3), mat, bevel=0.015)
            J.box(nm + 'Frame', (x, sy * 2.80, 2.35), (1.1, 0.05, 1.45), m['Rubber'], bevel=0.01)
    for sx in (-1, 1):
        for i, y in enumerate((-1.4, 1.4)):
            J.box('SideWindow_%s_%d' % (S(sx), i), (sx * 3.86, y, 2.35), (0.08, 0.95, 1.3),
                  m['Glass'], bevel=0.015)
    # ---- door (front centre): hinged double leaves, pivot on the hinge line ----
    J.box('DoorPost_L', (-0.75, -2.82, 0.9), (0.18, 0.14, 1.8), m['Rubber'], bevel=0.02)
    J.box('DoorPost_R', (0.75, -2.82, 0.9), (0.18, 0.14, 1.8), m['Rubber'], bevel=0.02)
    J.box('DoorLintel', (0, -2.82, 1.85), (1.7, 0.14, 0.18), m['Rubber'], bevel=0.02)
    for x, tag in ((-0.38, 'L'), (0.38, 'R')):
        parts = []
        parts.append(J.box('DoorPanel', (x, -2.86, 0.95), (0.68, 0.08, 1.7), m['Teal'], bevel=0.02))
        parts.append(J.box('DoorGlass', (x, -2.90, 1.25), (0.5, 0.05, 0.9), m['GlassLit'], bevel=0.01))
        if tag == 'R':
            parts.append(J.sphere('DoorHandle', (0.28, -2.90, 0.95), 0.05, m['Gold'], seg=16, rings=10))
        ln = 'DoorLeaf_%s' % tag
        leaf = J.join_objs(ln, parts)
        hinge_x = -0.72 if tag == 'L' else 0.72
        J.pivot_to(leaf, (hinge_x, -2.86, 0.95))
        moving[ln] = '이중문 경첩 회전, 회전축=Blender Z(Unity Y), 원점=경첩선(x=%.2f, y=-2.86)' % hinge_x
    J.box('Step_Lower', (0, -2.84, 0.10), (2.0, 0.28, 0.20), m['Concrete'], bevel=0.02)
    J.box('Step_Upper', (0, -2.80, 0.28), (1.8, 0.28, 0.18), m['Concrete'], bevel=0.02)
    # ---- gutters + downspouts at the eaves ----
    for sx in (-1, 1):
        J.tube('Gutter_%s' % S(sx), [(sx * 3.86, -2.80, 3.22), (sx * 3.86, 0, 3.22), (sx * 3.86, 2.80, 3.22)],
               0.09, m['Rubber'], bevel_seg=8)
        for sy in (-1, 1):
            J.tube('Downspout_%s_%s' % (S(sx), FB(sy)),
                   [(sx * 3.86, sy * 2.72, 3.2), (sx * 3.84, sy * 2.75, 1.6), (sx * 3.84, sy * 2.75, 0.08)],
                   0.06, m['Steel'], bevel_seg=8)
    # ---- planters with soil + leafy plants (on top of the plinth, z=1.2) ----
    for pi, (px, py) in enumerate(((-2.2, -2.3), (2.2, -2.3), (-2.2, 2.3), (2.2, 2.3))):
        tag = '%s%s' % (S(1 if px > 0 else -1), FB(1 if py > 0 else -1))
        J.box('Planter_%s' % tag, (px, py, 1.55), (1.7, 0.55, 0.7), m['Shell'], bevel=0.04)
        J.box('PlanterTrim_%s' % tag, (px, py, 1.92), (1.78, 0.62, 0.08), m['Teal'], bevel=0.02)
        J.box('PlanterSoil_%s' % tag, (px, py, 1.92), (1.55, 0.42, 0.10), m['Soil'], bevel=0.01)
        for k in range(3):
            ox = px - 0.5 + k * 0.5
            J.tube('PlantStem_%s_%d' % (tag, k), [(ox, py, 1.95), (ox + 0.05, py, 2.35), (ox, py, 2.65)],
                   0.035, m['Leaf'], bevel_seg=6)
            for li in range(7):
                ang = li * (2 * math.pi / 7) + k
                lx = ox + 0.20 * math.cos(ang)
                ly = py + 0.12 * math.sin(ang)  # tight ring so every leaf touches the stem
                lz = 2.35 + 0.18 * math.sin(li * 1.7 + k)
                J.sphere('PlantLeaf_%s_%d_%d' % (tag, k, li), (lx, ly, lz), 0.24, m['Leaf'],
                         seg=10, rings=6, scale=(1.0, 0.65, 0.22))
    # ---- hanging planters on the back wall (inside the glass) ----
    for hx, tag in ((-1.6, 'L'), (1.6, 'R')):
        J.box('HangPlanter_%s' % tag, (hx, 2.45, 2.0), (1.3, 0.4, 0.5), m['Shell'], bevel=0.04)
        J.box('HangSoil_%s' % tag, (hx, 2.45, 2.26), (1.15, 0.3, 0.08), m['Soil'], bevel=0.01)
        # chains reach the roof slope (was: dangling in mid-air at z=2.9)
        for ci, cx in enumerate((hx - 0.4, hx + 0.4)):
            J.tube('HangChain_%s_%d' % (tag, ci),
                   [(cx, 2.45, 2.25), (cx, 2.45, roof_pt(abs(cx)) - 0.05)], 0.02,
                   m['Steel'], bevel_seg=6)
        for k in range(3):
            ox = hx - 0.4 + k * 0.4
            J.tube('HangStem_%s_%d' % (tag, k), [(ox, 2.45, 2.28), (ox + 0.04, 2.45, 2.6), (ox, 2.45, 2.85)],
                   0.03, m['Leaf'], bevel_seg=6)
            for li in range(7):
                ang = li * (2 * math.pi / 7) + k
                lx = ox + 0.20 * math.cos(ang)
                ly = 2.45 + 0.12 * math.sin(ang)  # tight ring so every leaf touches the stem
                lz = 2.6 + 0.16 * math.sin(li * 1.7 + k)
                J.sphere('HangLeaf_%s_%d_%d' % (tag, k, li), (lx, ly, lz), 0.22, m['Leaf'],
                         seg=10, rings=6, scale=(1.0, 0.65, 0.22))
    # ---- roof vent cylinders on the slopes ----
    for i, (x, y) in enumerate(((-1.45, -1.0), (1.45, 1.0))):
        z = roof_pt(x)
        J.cyl('RoofVent_%d' % i, (x, y, z + 0.15), 0.16, 0.28, m['Teal'], verts=20)
        J.cone('RoofVentCap_%d' % i, (x, y, z + 0.36), 0.22, 0.06, 0.14, m['Shell'], verts=20)
    return moving

if __name__ == '__main__':
    tdir = os.path.join(J.ROOT, MID, 'textures')
    tex = sorted(f for f in os.listdir(tdir) if f.endswith('_base.png'))
    res = J.deliver(MID, (7.60, 5.60, 7.00), 30000, build_garden, lod=True,
                    notes='움직이는 부품: 이중문 2(경첩 Z 회전). 창은 불투명 청록, 밝은 창 4개 금색(발광).',
                    hq='피치 지붕 글라스하우스 로프트, 잎맥형 메인 리브+대각 베인+퍼린(튜브), 밝은 창 4개+전후·측면 창 멀리언, 문틀+이중문+계단 2단, 리지 벤트 3+피니얼, 화단 4+흙+잎 식물 12그루, 홈통+다운스파우트.',
                    textures=tex, before=(1824, 588))
    print('RESULT', json.dumps(res, ensure_ascii=False))
