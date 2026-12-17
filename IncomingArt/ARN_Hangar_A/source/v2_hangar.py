# JellyDrift v2 — ARN_Hangar_A full redesign (9.00 x 6.00 x 6.50 m, target ~25,000 tri)
# Arched lofted shell, corrugated closed door, hose reel, louvers. All 4 sides finished.
#
# 이름 규칙: L = -X쪽, R = +X쪽, F = 앞(-Y, 큰 문쪽), B = 뒤(+Y). 예) FrontWindow_L = 왼쪽 앞창.
# 움직이는 부품(COL_Parts, 원점=피벗):
#   DoorMain — 큰 주름문(판+리브 14+횡바 3+줄무늬+힌지 4+롤러 4 결합). 슬라이딩, 이동축=X(레일 방향),
#     원점=문 하단 중앙(0, -3.07, 0). 문틀/상부레일/문턱은 고정.
#   PersonDoor — 후면 출입문(문짝+손잡이 결합). 경첩 회전, 축=Blender Z(Unity Y),
#     원점=경첩선(-2.75, 3.06, 1.0).
#   HoseReel — 호스 릴(허브+코일 4단 결합). 회전축=Blender X(Unity X), 원점=릴 중심(4.55, -2.2, 1.6).
# 고정: Body(아치 셸), BasePlinth, 기둥, 퍼린, 루버, 창, 홈통, 벤트, 호스 브래킷/드롭/노즐.
import sys, os, math, json
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2 as J

MID = 'ARN_Hangar_A'

def arch_profile(n=56):
    """Closed arch loop in X-Z: half-ellipse arch (9m wide, 6.5m high) + floor edge."""
    pts = []
    for k in range(n + 1):
        t = math.pi * k / n          # 0..pi
        x = -4.5 * math.cos(t)       # -4.5 -> +4.5
        z = 6.5 * math.sin(t) ** 0.82
        pts.append((x, z))
    return pts  # loop already ends at (4.5,0); closed loop wraps last->first along the floor

def build_hangar(m):
    moving = {}
    S = lambda sx: 'L' if sx < 0 else 'R'
    FB = lambda sy: 'F' if sy < 0 else 'B'
    # ---- main arched shell: arch profile extruded along Y, capped gables ----
    prof = arch_profile(56)
    stations = []
    for y in (-3.0, -2.3, -1.2, 0.0, 1.2, 2.3, 3.0):
        stations.append([(x, y, z) for (x, z) in prof])
    J.loft('Body', stations, m['Shell'])
    # ---- concrete base plinth ----
    J.box('BasePlinth', (0, 0, 0.15), (9.2, 6.2, 0.30), m['Concrete'], bevel=0.02)
    for sx in (-1, 1):
        for y, tag in ((-2.9, 'F'), (0.0, 'M'), (2.9, 'B')):
            J.box('BaseGroove_%s_%s' % (S(sx), tag), (sx * 4.55, y, 0.32),
                  (0.06, 0.4, 0.05), m['Rubber'])
    # ---- corner columns (follow the arch spring line) ----
    for sx in (-1, 1):
        for sy in (-1, 1):
            J.box('CornerCol_%s_%s' % (S(sx), FB(sy)), (sx * 4.42, sy * 2.92, 1.05), (0.30, 0.30, 2.10),
                  m['Rubber'], bevel=0.03)
    # ---- ridge cap + purlins following the arch ----
    J.tube('RidgeCap', [(0, -3.05, 6.52), (0, 0, 6.52), (0, 3.05, 6.52)], 0.12, m['Teal'], bevel_seg=8)
    for i, fx in enumerate((-3.4, -2.55, -1.7, 1.7, 2.55, 3.4)):
        t = math.acos(max(-1.0, min(1.0, -fx / 4.5)))
        z = 6.5 * math.sin(t) ** 0.82
        J.tube('Purlin_%d' % i, [(fx, -3.0, z + 0.06), (fx, 0, z + 0.06), (fx, 3.0, z + 0.06)],
               0.07, m['Teal'], bevel_seg=6)
    # roof seam tubes across the arch (panel joints)
    for yi, y in enumerate((-2.4, -1.2, 0.0, 1.2, 2.4)):
        pts = []
        for fx in (-4.2, -2.8, -1.4, 0.0, 1.4, 2.8, 4.2):
            t = math.acos(max(-1.0, min(1.0, -fx / 4.5)))
            pts.append((fx, y, 6.5 * math.sin(t) ** 0.82 + 0.04))
        J.tube('RoofSeam_%d' % yi, pts, 0.04, m['Rubber'], bevel_seg=6)
    # anchor bolts along the base
    for i, x in enumerate((-4.0, -2.0, 0.0, 2.0, 4.0)):
        for sy in (-1, 1):
            J.cyl('AnchorBolt_%d_%s' % (i, FB(sy)), (x, sy * 3.05, 0.34), 0.06, 0.10, m['Steel'], verts=12)
    # gable louvers high on front + back
    for sy in (-1, 1):
        J.box('GableLouver_%s' % FB(sy), (0, sy * 3.04, 5.15), (1.4, 0.08, 0.9), m['Steel'], bevel=0.01)
        for s in range(4):
            J.box('GableLouverSlat_%s_%d' % (FB(sy), s), (0, sy * 3.08, 4.85 + s * 0.18),
                  (1.3, 0.06, 0.10), m['Rubber'], rot=(math.radians(sy * 30), 0, 0))
    for sy in (-1, 1):
        for i, fx in enumerate((-3.4, -1.7, 0.0, 1.7, 3.4)):
            t = math.acos(max(-1.0, min(1.0, -fx / 4.5)))
            z = 6.5 * math.sin(t) ** 0.82
            J.box('GableRib_%s_%d' % (FB(sy), i), (fx, sy * 3.02, z / 2), (0.14, 0.08, z),
                  m['Rubber'], bevel=0.01)
    # ---- closed door on front gable (y=-3): leaf parts joined into one sliding DoorMain ----
    J.box('DoorFrame', (0, -3.04, 2.45), (6.0, 0.16, 4.7), m['Rubber'], bevel=0.02)
    leaf_parts = []
    leaf_parts.append(J.box('DoorPanel', (0, -3.07, 2.30), (5.6, 0.08, 4.6), m['Teal'], bevel=0.02))
    for i in range(14):  # corrugation ribs
        x = -2.6 + i * 0.4
        leaf_parts.append(J.box('DoorRib', (x, -3.11, 2.30), (0.10, 0.06, 4.5), m['Steel'], bevel=0.01))
    for z in (0.7, 2.3, 3.9):
        leaf_parts.append(J.box('DoorBar', (0, -3.11, z), (5.6, 0.06, 0.16), m['Steel'], bevel=0.01))
    for x in (-2.5, 2.5):
        for z in (0.9, 3.7):
            leaf_parts.append(J.cyl('DoorHinge', (x, -3.08, z), 0.09, 0.12, m['Gold'], verts=16,
                                    rot=(math.radians(90), 0, 0)))
    leaf_parts.append(J.box('DoorStripe', (0, -3.12, 4.35), (5.6, 0.05, 0.22), m['Signal'], bevel=0.01))
    for x in (-2.6, -1.0, 1.0, 2.6):
        leaf_parts.append(J.cyl('DoorRoller', (x, -3.08, 0.15), 0.07, 0.06, m['Steel'], verts=16,
                                rot=(math.radians(90), 0, 0)))
    door = J.join_objs('DoorMain', leaf_parts)
    door['gentle_decimate'] = True  # thin corrugated panel: one gentle 0.70 pass only
    J.pivot_to(door, (0, -3.07, 0.0))
    moving['DoorMain'] = '주름문 슬라이딩, 이동축=X(레일 방향), 원점=문 하단 중앙'
    J.box('DoorRail_Top', (0, -3.06, 4.85), (6.6, 0.14, 0.18), m['Steel'], bevel=0.02)
    for i, x in enumerate((-3.1, 3.1)):
        J.box('DoorRailEnd_%s' % ('L' if x < 0 else 'R'), (x, -3.06, 2.45), (0.18, 0.14, 4.7), m['Steel'], bevel=0.02)
    J.box('DoorThreshold', (0, -2.92, 0.38), (6.0, 0.36, 0.16), m['Concrete'], bevel=0.02)
    # team sign above door
    J.box('TeamSign', (0, -3.08, 5.35), (2.4, 0.10, 0.6), m['TeamO'], bevel=0.02)
    J.box('SignStripe', (0, -3.10, 5.05), (2.4, 0.06, 0.10), m['Signal'], bevel=0.01)
    # ---- front + back windows (flanking door / rear row) ----
    for x, tag in ((-3.7, 'L'), (3.7, 'R')):
        J.box('FrontWindow_%s' % tag, (x, -3.04, 2.6), (0.9, 0.10, 1.1), m['Glass'], bevel=0.02)
        J.box('FrontWindowFrame_%s' % tag, (x, -3.02, 2.6), (1.05, 0.06, 1.25), m['Rubber'], bevel=0.01)
    for x, tag in ((-3.4, 'L_Out'), (-1.15, 'L_In'), (1.15, 'R_In'), (3.4, 'R_Out')):
        J.box('BackWindow_%s' % tag, (x, 3.04, 2.6), (0.9, 0.10, 1.1), m['Glass'], bevel=0.02)
        J.box('BackWindowFrame_%s' % tag, (x, 3.02, 2.6), (1.05, 0.06, 1.25), m['Rubber'], bevel=0.01)
    # ---- side wall panels + seams on the arch flanks ----
    for sx in (-1, 1):
        for i, y in enumerate((-2.2, -0.7, 0.7, 2.2)):
            J.box('WallPanel_%s_%d' % (S(sx), i), (sx * 4.48, y, 1.15), (0.08, 1.3, 2.0),
                  m['Shell'], bevel=0.015)
            J.box('WallSeam_%s_%d' % (S(sx), i), (sx * 4.52, y + 0.68, 1.15), (0.05, 0.05, 2.0),
                  m['Rubber'])
        # side windows high on the arch
        for i, y in enumerate((-1.8, 1.8)):
            tag = 'F' if y < 0 else 'B'
            J.box('SideWindow_%s_%s' % (S(sx), tag), (sx * 4.42, y, 3.4), (0.10, 1.1, 0.9),
                  m['Glass'], bevel=0.02, rot=(0, math.radians(sx * -28), 0))
            J.box('SideWindowFrame_%s_%s' % (S(sx), tag), (sx * 4.40, y, 3.4), (0.07, 1.25, 1.05),
                  m['Rubber'], bevel=0.01, rot=(0, math.radians(sx * -28), 0))
        # louvers low on each side
        for li, y in enumerate((-1.2, 1.2)):
            tag = 'F' if y < 0 else 'B'
            J.box('Louver_%s_%s' % (S(sx), tag), (sx * 4.50, y, 1.9), (0.08, 1.2, 1.0), m['Steel'],
                  bevel=0.01)
            for s in range(5):
                J.box('LouverSlat_%s_%s_%d' % (S(sx), tag, s), (sx * 4.55, y, 1.55 + s * 0.18),
                      (0.06, 1.1, 0.10), m['Rubber'], rot=(0, math.radians(sx * 35), 0))
    # ---- hose reel on the right flank (hub + coils joined, spins about X) ----
    reel_parts = []
    reel_parts.append(J.cyl('HoseHub', (4.55, -2.2, 1.6), 0.35, 0.22, m['Steel'], verts=28,
                            rot=(0, math.radians(90), 0)))
    for i, r in enumerate((0.69, 0.62, 0.55, 0.48)):
        reel_parts.append(J.torus('HoseCoil', (4.62, -2.2, 1.6), r, 0.075, m['Rubber'],
                                  major_seg=80, minor_seg=12, rot=(0, math.radians(90), 0)))
    J.join_objs('HoseReel', reel_parts)
    moving['HoseReel'] = '호스 릴 회전, 회전축=Blender X(Unity X), 원점=릴 중심(4.55, -2.2, 1.6)'
    J.box('HoseBracket', (4.50, -2.2, 2.35), (0.10, 0.5, 0.18), m['Steel'], bevel=0.01)
    J.tube('HoseDrop', [(4.58, -2.2, 1.05), (4.60, -2.35, 0.6), (4.56, -2.5, 0.45)],
           0.06, m['Rubber'], bevel_seg=8)
    J.cone('HoseNozzle', (4.56, -2.52, 0.42), 0.09, 0.05, 0.22, m['Gold'], verts=20,
           rot=(math.radians(35), 0, 0))
    # ---- upper wall panels following the arch slope + personnel door (back) ----
    for sx in (-1, 1):
        for i, y in enumerate((-2.2, -0.7, 0.7, 2.2)):
            J.box('WallPanelUpper_%s_%d' % (S(sx), i), (sx * 4.28, y, 2.6), (0.08, 1.3, 1.2),
                  m['Shell'], bevel=0.015, rot=(0, math.radians(sx * -13.5), 0))
    J.box('PersonDoorFrame', (-2.3, 3.04, 1.05), (1.1, 0.08, 2.1), m['Rubber'], bevel=0.02)
    pd_parts = []
    pd_parts.append(J.box('PersonDoorPanel', (-2.3, 3.06, 1.0), (0.9, 0.06, 1.9), m['Teal'], bevel=0.02))
    pd_parts.append(J.box('PersonDoorHandle', (-1.95, 3.09, 1.0), (0.05, 0.04, 0.3), m['Gold'], bevel=0.01))
    pd = J.join_objs('PersonDoor', pd_parts)
    pd['gentle_decimate'] = True  # thin panel: one gentle 0.70 pass only
    J.pivot_to(pd, (-2.75, 3.06, 1.0))
    moving['PersonDoor'] = '출입문 경첩 회전, 회전축=Blender Z(Unity Y), 원점=경첩선(-2.75, 3.06)'
    for i, (x, y) in enumerate(((-4.3, -2.8), (-4.3, 2.8), (4.3, -2.8), (4.3, 2.8),
                                (-1.5, -3.0), (1.5, -3.0), (-1.5, 3.0), (1.5, 3.0))):
        J.box('AnchorPlate_%d' % i, (x, y, 0.32), (0.2, 0.2, 0.04), m['Steel'], bevel=0.01)
    # ---- roof vents, gutters, downspouts ----
    for i, (x, y) in enumerate(((-2.0, -1.0), (2.0, 1.0))):
        t = math.acos(max(-1.0, min(1.0, -x / 4.5)))
        z = 6.5 * math.sin(t) ** 0.82
        J.cyl('RoofVent_%d' % i, (x, y, z + 0.18), 0.22, 0.36, m['Teal'], verts=24)
        J.cone('RoofVentCap_%d' % i, (x, y, z + 0.45), 0.32, 0.08, 0.18, m['Shell'], verts=24)
    for sx in (-1, 1):
        J.tube('Gutter_%s' % S(sx), [(sx * 4.52, -3.05, 0.85), (sx * 4.52, 0, 0.85), (sx * 4.52, 3.05, 0.85)],
               0.09, m['Rubber'], bevel_seg=8)
        for sy in (-1, 1):
            J.tube('Downspout_%s_%s' % (S(sx), FB(sy)),
                   [(sx * 4.55, sy * 3.0, 0.85), (sx * 4.62, sy * 3.05, 0.4), (sx * 4.62, sy * 3.05, 0.08)],
                   0.06, m['Steel'], bevel_seg=8)
    return moving

if __name__ == '__main__':
    tdir = os.path.join(J.ROOT, MID, 'textures')
    tex = sorted(f for f in os.listdir(tdir) if f.endswith('_base.png'))
    res = J.deliver(MID, (9.00, 6.00, 6.50), 25000, build_hangar, lod=True,
                    notes='움직이는 부품: 큰 문 1(슬라이딩 X), 출입문 1(경첩 Z), 호스 릴 1(X 회전). 문은 닫힌 상태.',
                    hq='아치 로프트 셸(반타원 지붕+게이블), 주름 문(14개 리브+횡바+힌지+상부 레일+문턱), 퍼린+리지 캡+게이블 리브, 호스 릴(3단 코일+노즐+드롭 호스), 루버+전후·측면 창, 홈통+다운스파우트 4개, 지붕 벤트 2, 모서리 기둥+베이스 플린스.',
                    textures=tex, before=(1660, 544))
    print('RESULT', json.dumps(res, ensure_ascii=False))
