import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import *
v, f, uv, tex, w, rawv = body(); h = J['HandL']; a = unit(V(.068, 0, -.087)); q = (v - h) @ a; m = rawv[:, 0] > .5; i = np.flatnonzero(m)[np.argmax(q[m])]
print('DBG', h, 'tip raw', rawv[i], 'warped', v[i], 'x', q[i], {k: round(float(x[i]), 3) for k, x in w.items() if x[i] > .001})
for t in (.5, .6, .7, .8): j = np.argmin(np.abs(rawv @ (V(1, 0, -1) / 2 ** .5) - t) + 9 * (rawv[:, 0] < .3) + np.abs(rawv[:, 1])); print('DBG', t, rawv[j], v[j], {k: round(float(x[j]), 3) for k, x in w.items() if x[j] > .001})
