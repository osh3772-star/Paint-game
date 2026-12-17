# JellyDrift v2 — ARN_Baffle_A full redesign (4.00 x 0.35 x 2.00 m, target ~6,000 tri)
# Arena acoustic wall: repeating wedge absorption slats, top groove, seamless X tiling.
#
# 이름 규칙: F = 앞(-Y), B = 뒤(+Y), L = -X쪽 끝, R = +X쪽 끝, C = 중앙.
# 움직이는 부품 없음 — 전원 COL_Geo(고정). X 4m 반복 모듈, 양 끝 x=±2.0면이 평평해
# 3개 연속 배치 시 틈 없음. 원점 하단 중앙.
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2 as J

MID = 'ARN_Baffle_A'

def slat(name, x0, yface, zc, mat):
    """Wedge absorption slat along X at face yface (+1 front / -1 back), centred at height zc.
    Cross-section in Y-Z: base at the wall face (y=+-0.075), tapered tip at y=+-0.165."""
    w = 0.30  # slat length along X
    h = 0.34  # slat height along Z
    yb = yface * 0.075
    yt = yface * 0.165
    prof = [(x0, yb, zc - h / 2), (x0, yt, zc - h / 2 * 0.55), (x0, yt, zc + h / 2 * 0.55),
            (x0, yb, zc + h / 2)]
    st1 = [(x, y, z) for (x, y, z) in prof]
    st2 = [(x0 + w, y, z) for (x, y, z) in prof]
    return (name, [st1, st2], mat)

def build_baffle(m):
    FB = lambda sy: 'F' if sy < 0 else 'B'
    # ---- core slab with chamfered top edge (loft, not a plain box), 0.15 thick ----
    # stations are (x, y, z) rings: ring = rectangle in X-Y at height z
    def rect_ring(z, hx=2.0, hy=0.075):
        return [(-hx, -hy, z), (hx, -hy, z), (hx, hy, z), (-hx, hy, z)]
    J.loft('Body', [rect_ring(0.0), rect_ring(1.86), rect_ring(1.94, 1.96, 0.072),
                    rect_ring(2.0, 1.94, 0.07)], m['Baffle'])
    # ---- wedge absorption slats, both faces, 10 per face, two rows (z 0.62 / 1.17) ----
    for sy in (-1, 1):
        for i in range(10):
            x0 = -1.9 + i * 0.38
            zc = 0.62 if i % 2 == 0 else 1.17
            name, stations, mat = slat('Slat_%s_%d' % (FB(sy), i), x0, sy, zc, m['Baffle'])
            J.loft(name, stations, mat)
            # flattened dome studs embedded in the slat tip (stay inside 0.35 m depth)
            for k, dx in enumerate((0.08, 0.22)):
                J.sphere('SlatStud_%s_%d_%d' % (FB(sy), i, k),
                         (x0 + dx, sy * 0.148, zc + (-0.08 if k == 0 else 0.08)), 0.05,
                         m['Rubber'], seg=8, rings=6, scale=(1, 0.5, 1))
        # shadow-gap strips between/around the slat rows
        for gi, gz in enumerate((0.365, 0.895, 1.42)):
            J.box('RowGap_%s_%d' % (FB(sy), gi), (0, sy * 0.085, gz), (3.8, 0.03, 0.05),
                  m['Steel'])
    # ---- top groove: recessed channel + twin rails along the full top ----
    J.box('TopGroove', (0, 0, 1.96), (3.9, 0.10, 0.06), m['Rubber'], bevel=0.01)
    for sy in (-1, 1):
        J.box('TopRail_%s' % FB(sy), (0, sy * 0.13, 1.99), (4.0, 0.06, 0.08), m['Steel'], bevel=0.015)
    # ---- base trim + bottom rail ----
    J.box('BaseTrim', (0, 0, 0.10), (4.0, 0.34, 0.20), m['Rubber'], bevel=0.02)
    J.box('BaseRail', (0, 0, 0.24), (4.0, 0.35, 0.06), m['Steel'], bevel=0.01)
    # ---- signal stripes front + back ----
    for sy in (-1, 1):
        J.box('Stripe_%s' % FB(sy), (0, sy * 0.155, 1.62), (3.8, 0.03, 0.16), m['Signal'], bevel=0.01)
        J.box('StripeUnder_%s' % FB(sy), (0, sy * 0.155, 1.50), (3.8, 0.02, 0.05), m['TeamO'],
              bevel=0.005)
    # ---- end frame posts (flush at x=+-2.0 so 3-in-a-row tiles with no gap) + feet ----
    for sx in (-1, 1):
        tag = 'L' if sx < 0 else 'R'
        J.box('FramePost_%s' % tag, (sx * 1.97, 0, 1.0), (0.06, 0.34, 2.0), m['Steel'], bevel=0.015)
        J.box('EndBar_%s' % tag, (sx * 1.97, 0, 1.85), (0.06, 0.34, 0.10), m['Rubber'], bevel=0.01)
        J.box('Foot_%s' % tag, (sx * 1.85, 0, 0.05), (0.30, 0.34, 0.10), m['Rubber'], bevel=0.02)
        J.box('TeamCap_%s' % tag, (sx * 1.99, 0, 1.35), (0.04, 0.30, 0.5), m['TeamO'], bevel=0.01)
    # ---- centre foot (bottom-centre origin marker) ----
    J.box('Foot_C', (0, 0, 0.05), (0.30, 0.34, 0.10), m['Rubber'], bevel=0.02)
    J.box('CentreMark', (0, 0.16, 0.45), (0.12, 0.02, 0.12), m['Signal'])
    return None

if __name__ == '__main__':
    tdir = os.path.join(J.ROOT, MID, 'textures')
    tex = sorted(f for f in os.listdir(tdir) if f.endswith('_base.png'))
    res = J.deliver(MID, (4.00, 0.35, 2.00), 6000, build_baffle, lod=False,
                    notes='X 4m 반복 모듈. 양 끝 x=±2.0면이 평평해 3개 연속 배치 시 틈 없음. 원점 하단 중앙. 움직이는 부품 없음.',
                    hq='쐐기형 흡음 슬랫 20개(전후 10개씩, 2단 지그재그)+돔 스터드, 행간 섀도우 갭 스트립, 상단 홈(리세스 채널+트윈 레일), 베이스 트림+레일, 전후 신호 띠+팀색 언더라인, 끝 프레임 포스트(틈 없음)+발 3개, 천공 텍스처.',
                    textures=tex, before=(388, None))
    print('RESULT', json.dumps(res, ensure_ascii=False))
