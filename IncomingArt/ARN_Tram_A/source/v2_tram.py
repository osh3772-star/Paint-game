# JellyDrift v2 — ARN_Tram_A full redesign (3.00 x 8.00 x 3.10 m, target ~30,000 tri)
# Lofted curved body, PBR textures, smooth shading. No box/cylinder-only forms.
#
# 이름 규칙: L = -X쪽, R = +X쪽, F = 앞(-Y, 선수), B = 뒤(+Y). 예) Door_L_F = 왼쪽 앞문.
# 움직이는 부품(COL_Parts, 원점=피벗):
#   Wheel_F0_L/R, Wheel_F1_L/R, Wheel_B0_L/R, Wheel_B1_L/R — 바퀴(타이어+허브+스포크 결합).
#     원점=차축 중심, 회전축=Blender X(Unity X). 대차 F(y=-2.4)/B(y=+2.4), 차축 0/1.
#   Axle_F0/F1/B0/B1 — 차축, 바퀴와 함께 X축 회전. 원점=차축 중심.
#   Bogie_F/B — 대차 프레임, 요(yaw) 회전 가능. 원점=대차 중심, 축=Blender Z(Unity Y).
#   FanRotor_F/R — 지붕 AC 팬(팬+허브 결합), 회전축=Blender Z(Unity Y). 원점=팬 중심.
#   Door_L_F/L_B/R_F/R_B — 슬라이딩 문(문짝+유리+손잡이+이음새 결합). 원점=문 중심, 이동축=Y(옆으로 미끄러짐).
#   Mirror_L/R — 미러(팔+거울 결합), 접이축=Blender Z. 원점=팔 베이스.
#   Suspension_* — 현가(댐퍼), Z 압축. 원점=댐퍼 중심.
# 고정: Body, Roof, Chassis, WindowBand, Stripe류, RoofUnit, 램프, 범퍼, 스커트, 배터리.
# 팬터그래프 없음(높이 3.10m 초과 방지 — 저상 페어링+비컨으로 대체).
import sys, os, math, json
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2 as J

MID = 'ARN_Tram_A'

def ring(y, a, b, cz, n=3.2, count=44):
    return [(x, y, z) for (x, z) in J.superellipse_pts(a, b, n, cz, count)]

def build_tram(m):
    moving = {}
    S = lambda sx: 'L' if sx < 0 else 'R'   # side: -X = L, +X = R
    # ---- main lofted body (tapered nose + tail, rounded superellipse section) ----
    stations = [
        ring(-4.00, 1.02, 0.95, 1.50, 3.0),
        ring(-3.85, 1.30, 1.20, 1.55, 3.1),
        ring(-3.50, 1.45, 1.32, 1.58, 3.2),
        ring(-2.80, 1.50, 1.35, 1.55, 3.2),
        ring(-1.00, 1.50, 1.35, 1.55, 3.2),
        ring( 1.00, 1.50, 1.35, 1.55, 3.2),
        ring( 2.80, 1.50, 1.35, 1.55, 3.2),
        ring( 3.50, 1.45, 1.32, 1.58, 3.2),
        ring( 3.85, 1.32, 1.20, 1.55, 3.1),
        ring( 4.00, 1.08, 0.95, 1.50, 3.0),
    ]
    J.loft('Body', stations, m['Shell'])
    # ---- curved roof shell (thin cap, stays inside 3.10 m) ----
    roof = [
        ring(-3.60, 1.10, 0.16, 2.70, 3.0, 36),
        ring(-3.30, 1.38, 0.18, 2.72, 3.0, 36),
        ring(-2.00, 1.44, 0.18, 2.72, 3.0, 36),
        ring( 0.00, 1.44, 0.18, 2.72, 3.0, 36),
        ring( 2.00, 1.44, 0.18, 2.72, 3.0, 36),
        ring( 3.30, 1.38, 0.18, 2.72, 3.0, 36),
        ring( 3.60, 1.10, 0.16, 2.70, 3.0, 36),
    ]
    J.loft('Roof', roof, m['Rubber'])
    # ---- lower chassis loft ----
    ch = [
        ring(-3.70, 1.20, 0.50, 0.50, 2.6, 32),
        ring(-3.30, 1.32, 0.52, 0.52, 2.6, 32),
        ring( 0.00, 1.34, 0.52, 0.52, 2.6, 32),
        ring( 3.30, 1.32, 0.52, 0.52, 2.6, 32),
        ring( 3.70, 1.20, 0.50, 0.50, 2.6, 32),
    ]
    J.loft('Chassis', ch, m['Rubber'])
    # ---- wraparound window band (glass) ----
    band = []
    for y in (-3.45, -2.5, 0.0, 2.5, 3.45):
        band.append(ring(y, 1.53, 0.32, 2.05, 3.0, 36))
    J.loft('WindowBand', band, m['Glass'])
    # window band trim rails (top + bottom, both sides) — tubes hugging the glass
    for sx in (-1, 1):
        for z, tag in ((1.74, 'Lower'), (2.36, 'Upper')):
            J.tube('WinTrim_%s_%s' % (S(sx), tag),
                   [(sx * 1.53, -3.4, z), (sx * 1.53, 0, z), (sx * 1.53, 3.4, z)],
                   0.035, m['Rubber'], bevel_seg=6)
    # ---- teal + signal wave stripes (lofted bands) ----
    for nm, cz, b, mat in (('WaveStripe', 1.02, 0.10, m['Teal']),
                           ('SignalStripe', 1.24, 0.05, m['Signal'])):
        st = [ring(y, 1.535, b, cz, 3.0, 36) for y in (-3.5, 0.0, 3.5)]
        J.loft(nm, st, mat)
    # ---- windshield: bowed curved glass panel on the nose (Solidify -> closed solid) ----
    def arc(y0, z0, z1, bow):
        pts = []
        for i in range(13):
            x = -1.15 + 2.30 * i / 12
            t = i / 12
            z = z0 + (z1 - z0) * t
            y = y0 - bow * (1 - (x / 1.15) ** 2)
            pts.append((x, y, z))
        return pts
    ws = J.loft('Windshield', [arc(-4.08, 1.68, 1.72, 0.10), arc(-3.98, 2.38, 2.42, 0.16)],
                m['DarkGlass'], closed=False, caps=False)
    _sw = ws.modifiers.new('Solidify', 'SOLIDIFY')  # closed solid, no open boundary
    _sw.thickness = 0.02
    ws['no_decimate'] = True  # thin solidify shell: collapse decimation opens its rim
    # destination sign (lit) above windshield — seated on the nose slope (was floating 35mm)
    J.box('DestSign', (0, -3.93, 2.72), (1.5, 0.08, 0.30), m['GlassLit'], bevel=0.02,
          rot=(math.radians(-12), 0, 0))
    # wipers (proud of the bowed glass)
    for sx in (-1, 1):
        J.box('Wiper_%s' % S(sx), (sx * 0.45, -4.12, 2.05), (0.05, 0.03, 0.55), m['Rubber'],
              rot=(math.radians(-12), 0, math.radians(sx * 18)))
    # ---- doors (2 per side, sliding): leaf+glass+handle+seams joined into one moving part ----
    for sx in (-1, 1):
        for dy, tag in ((-1.2, 'F'), (1.2, 'B')):
            parts = []
            parts.append(J.box('DoorLeaf', (sx * 1.53, dy, 1.38), (0.05, 1.05, 1.55),
                               m['Teal'], bevel=0.015))
            parts.append(J.box('DoorWin', (sx * 1.555, dy, 1.95), (0.03, 0.65, 0.48),
                               m['DarkGlass'], bevel=0.01))
            parts.append(J.cyl('DoorHandle', (sx * 1.545, dy + 0.32, 1.35), 0.025, 0.28,
                               m['Steel'], verts=16, rot=(math.radians(90), 0, 0)))
            for ey in (dy - 0.55, dy + 0.55):
                parts.append(J.box('DoorSeam', (sx * 1.545, ey, 1.38),
                                   (0.03, 0.04, 1.55), m['Rubber']))
            dn = 'Door_%s_%s' % (S(sx), tag)
            dj = J.join_objs(dn, parts)
            dj['gentle_decimate'] = True  # thin glass plate inside the leaf: one gentle 0.70 pass only
            moving[dn] = '슬라이딩 문, 이동축=Y(옆으로 미끄러짐), 원점=문 중심'
            J.box('DoorStep_%s_%s' % (S(sx), tag), (sx * 1.50, dy, 0.62), (0.10, 1.0, 0.06),
                  m['Steel'], bevel=0.01)
        # mullions between/around doors (embedded into the window band)
        for i, y in enumerate((-3.0, -2.0, 0.0, 2.0, 3.0)):
            J.box('Mullion_%s_%d' % (S(sx), i), (sx * 1.53, y, 2.05), (0.06, 0.10, 0.66),
                  m['Rubber'], bevel=0.01)
        # chevrons on the wave stripe
        for i, y in enumerate((-2.6, -0.9, 0.9, 2.6)):
            J.box('Chevron_%s_%d' % (S(sx), i), (sx * 1.55, y, 1.02), (0.04, 0.5, 0.13),
                  m['Signal'], rot=(math.radians(20 if y > 0 else -20), 0, 0))
        # side skirt + ribs
        J.box('Skirt_%s' % S(sx), (sx * 1.36, 0, 0.32), (0.06, 6.6, 0.38), m['Rubber'], bevel=0.02)
        for i, y in enumerate((-2.4, -0.8, 0.8, 2.4)):
            J.box('SkirtRib_%s_%d' % (S(sx), i), (sx * 1.40, y, 0.32), (0.04, 0.10, 0.38),
                  m['Steel'], bevel=0.01)
        # team plate between the doors (L=orange, R=blue)
        tm = m['TeamO'] if sx < 0 else m['TeamB']
        J.box('TeamPlate_%s' % S(sx), (sx * 1.545, 0, 1.45), (0.04, 1.3, 0.55), tm, bevel=0.01)
        # mirror arm + mirror joined, pivot at the arm base (fold axis Z)
        arm = J.tube('MirrorArm', [(sx * 1.30, -3.55, 2.30), (sx * 1.53, -3.66, 2.26)],
                     0.025, m['Steel'], bevel_seg=6)
        mir = J.box('Mirror', (sx * 1.54, -3.68, 2.18), (0.05, 0.14, 0.30), m['DarkGlass'],
                    bevel=0.01)
        mn = 'Mirror_%s' % S(sx)
        mj = J.join_objs(mn, [arm, mir])
        J.pivot_to(mj, (sx * 1.32, -3.55, 2.30))  # hinge at the arm base, inside the body skin
        moving[mn] = '미러 접이, 회전축=Blender Z(Unity Y), 원점=팔 베이스'
    # ---- roof equipment: AC units, vents, rails ----
    for y, tag in ((-1.8, 'F'), (1.8, 'B')):
        J.box('RoofUnit_%s' % tag, (0, y, 2.92), (1.7, 1.6, 0.30), m['Shell'], bevel=0.04)
        for g in range(5):
            J.box('RoofUnitGrille_%s_%d' % (tag, g), (-0.6 + g * 0.3, y, 3.07), (0.10, 1.3, 0.04),
                  m['Steel'], bevel=0.01)
        fan = J.cyl('ACFan', (0, y, 3.08), 0.34, 0.04, m['Steel'], verts=32)
        hub = J.cyl('ACFanHub', (0, y, 3.08), 0.10, 0.04, m['Rubber'], verts=16)
        fn = 'FanRotor_%s' % tag
        J.join_objs(fn, [fan, hub])
        moving[fn] = 'AC 팬 회전, 회전축=Blender Z(Unity Y), 원점=팬 중심'
    for x, tag in ((-0.7, 'L'), (0.7, 'R')):
        J.cyl('RoofVent_%s' % tag, (x, 0, 2.95), 0.17, 0.20, m['Teal'], verts=24)
        J.cone('RoofVentCap_%s' % tag, (x, 0, 3.06), 0.24, 0.06, 0.08, m['Shell'], verts=24)
    for sx in (-1, 1):
        J.tube('RoofRail_%s' % S(sx), [(sx * 1.15, -3.2, 3.00), (sx * 1.15, 0, 3.02), (sx * 1.15, 3.2, 3.00)],
               0.03, m['Steel'], bevel_seg=6)
        for i, y in enumerate((-2.6, 0.0, 2.6)):
            J.cyl('RoofRailPost_%s_%d' % (S(sx), i), (sx * 1.15, y, 2.95), 0.025, 0.14,
                  m['Steel'], verts=12)
    # low roof fairing + beacon (pantograph removed: would break the 3.10 m height)
    J.box('RoofFairing', (0, 0, 2.95), (0.9, 0.9, 0.10), m['Steel'], bevel=0.01)
    J.sphere('RoofBeacon', (0, 0, 3.03), 0.05, m['Lamp'], seg=16, rings=10)
    # ---- headlights / taillights / bumpers ----
    red = J.pbr_material('ARN_Tram_A', 'tailred', 0.2, 'TailRed',
                         emission=(0.75, 0.05, 0.02), emission_strength=1.2)
    for sx in (-1, 1):
        J.cyl('HeadlampHouse_%s' % S(sx), (sx * 0.95, -3.96, 1.00), 0.17, 0.10, m['Steel'], verts=24,
              rot=(math.radians(90), 0, 0))
        J.sphere('Headlamp_%s' % S(sx), (sx * 0.95, -4.00, 1.00), 0.12, m['Lamp'], seg=20, rings=12,
                 scale=(1, 0.6, 1))
        J.cyl('TailLampHouse_%s' % S(sx), (sx * 0.95, 3.96, 1.00), 0.15, 0.10, m['Steel'], verts=24,
              rot=(math.radians(90), 0, 0))
        J.sphere('TailLamp_%s' % S(sx), (sx * 0.95, 4.00, 1.00), 0.10, red, seg=20, rings=12,
                 scale=(1, 0.6, 1))
    J.box('Bumper_F', (0, -3.98, 0.55), (2.5, 0.28, 0.30), m['Rubber'], bevel=0.06)
    J.box('Bumper_B', (0, 3.98, 0.55), (2.5, 0.28, 0.30), m['Rubber'], bevel=0.06)
    # ---- bogies, wheels, axles, suspension, underbody ----
    # wheels moved outboard (x=+-1.32) so the tire face sits proud of the skirt (was hidden inside chassis)
    for by, btag in ((-2.4, 'F'), (2.4, 'B')):
        bn = 'Bogie_%s' % btag
        J.box(bn, (0, by, 0.48), (2.5, 1.7, 0.32), m['Steel'], bevel=0.03)
        moving[bn] = '대차 요(yaw) 회전 가능, 회전축=Blender Z(Unity Y), 원점=대차 중심'
        for ai, wy in enumerate((by - 0.55, by + 0.55)):
            an = 'Axle_%s%d' % (btag, ai)
            J.cyl(an, (0, wy, 0.395), 0.09, 2.64, m['Steel'],
                  verts=20, rot=(0, math.radians(90), 0))
            moving[an] = '차축 회전, 회전축=Blender X(Unity X), 원점=차축 중심'
            for sx in (-1, 1):
                tire = J.torus('Wheel', (sx * 1.32, wy, 0.395),
                               0.30, 0.095, m['Rubber'], major_seg=44, minor_seg=14,
                               rot=(0, math.radians(90), 0))
                hub = J.cyl('WheelHub', (sx * 1.34, wy, 0.395),
                            0.16, 0.14, m['Steel'], verts=24, rot=(0, math.radians(90), 0))
                spokes = []
                for k in range(5):
                    spokes.append(J.box('WheelSpoke', (sx * 1.42, wy, 0.395), (0.05, 0.52, 0.07),
                                        m['Steel'], rot=(math.radians(k * 72), 0, 0)))
                wn = 'Wheel_%s%d_%s' % (btag, ai, S(sx))
                J.join_objs(wn, [tire, hub] + spokes)
                moving[wn] = '바퀴 회전, 회전축=Blender X(Unity X), 원점=차축 중심'
            for sx in (-1, 1):
                sn = 'Suspension_%s%d_%s' % (btag, ai, S(sx))
                J.cyl(sn, (sx * 0.7, wy, 0.60), 0.05, 0.30, m['Gold'], verts=12)
                moving[sn] = '현가 압축, 이동축=Z, 원점=댐퍼 중심'
    J.box('UnderBattery', (0, 0, 0.32), (1.7, 2.2, 0.42), m['Steel'], bevel=0.03)
    J.box('UnderBox_L', (-0.8, -1.6, 0.30), (0.9, 1.2, 0.36), m['Teal'], bevel=0.02)
    J.box('UnderBox_R', (0.8, 1.6, 0.30), (0.9, 1.2, 0.36), m['Teal'], bevel=0.02)
    return moving

if __name__ == '__main__':
    tdir = os.path.join(J.ROOT, MID, 'textures')
    tex = sorted(f for f in os.listdir(tdir) if f.endswith('_base.png'))
    res = J.deliver(MID, (3.00, 8.00, 3.10), 30000, build_tram, lod=True,
                    notes='움직이는 부품: 바퀴 8(차축 X 회전), 차축 4, 대차 2(요), AC 팬 2(Z 회전), 문 4(슬라이딩 Y), 미러 2(접이 Z), 현가 8(Z 압축). 선수 -Y(Blender) = +Z(Unity).',
                    hq='로프트 곡선 차체(테이퍼 노즈·테일), 곡면 윈드실드+와이퍼, 래핑 윈도우 밴드+멀리언, 문짝+유리+손잡이+스텝, 물결 띠 2단+셰브론, 지붕 AC 2+팬+벤트+레일+페어링+비컨, 대차+토러스 타이어+스포크 휠+차축+현가, 헤드/테일램프+범퍼, 팀 플레이트 양면.',
                    textures=tex, before=(2004, 644))
    print('RESULT', json.dumps(res, ensure_ascii=False))
