import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import *
bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio()
for k in (1, 2, 3):
    SEED['CHR_Popo_Body'] = k; v, f, uv, tex, _ = [*raw('CHR_Popo_Body'), 0]; o = show(v, f, colour(f, uv, tex, len(v)), 's')
    for j, (t, d, h) in enumerate((((.62, -.12, -.34), (0, -1, .1), .42), ((.62, -.12, -.34), (1, 0, .3), .42), ((.62, -.12, -.34), (.5, 0, -1), .42), ((-.62, -.12, -.34), (-.5, 0, -1), .42), ((0, 0, .58), (.3, -1, .05), .95))): shoot(cam, DATA / f'seed{(k - 1) * 5 + j}.png', t, d, h, (420, 420))
    for side in (1, -1):
        s = f[(v[f].mean(1)[:, 0] * side > .5)]; p = v * V(side, 1, 1); ax = unit(V(1, 0, -1)); c = p[s].mean(1); q = p
        for t in (.62, .66, .70, .74):   # separate loops around the fingers in a cross-section
            m = ((q @ ax)[s] > t).any(1) & ((q @ ax)[s] <= t).any(1); e = s[m]; par = {}
            def find(a):
                while par.setdefault(a, a) != a: a = par[a]
                return a
            for tri in e.tolist(): a = find(tri[0]); par[find(tri[1])] = a; par[find(tri[2])] = find(a)
            print('LOOPS seed', k, 'side', side, t, len({find(x) for tri in e.tolist() for x in tri}))
    bpy.data.objects.remove(o)
