import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake import *
import pickle
keys, out = pickle.loads((DATA / 'baked.pkl').read_bytes()); h = out['outfit-popo'][0]
a, e, w = J['ArmL'], J['ForeL'], J['HandL']; d1, d2 = unit(e - a), unit(w - e)
# inner elbow direction in the review poses: forearm folds forward (-y) and up
v = h.v; keep = v[:, 0] > .2
for t in np.arange(-.12, .17, .03):
    ax = d1 if t < 0 else d2; s = (v - e) @ ax; k = keep & (np.abs(s - t) < .012); q = v[k] - e; q = q - (q @ ax)[:, None] * ax; r = norm(q); n = h.n[k]; out_ = np.einsum('ij,ij->i', unit(q), n) > 0
    fr = q[:, 1] < -.5 * r; bk = q[:, 1] > .5 * r; up = q @ np.array([.67, 0, .74]) > .5 * r; dn = q @ np.array([.67, 0, .74]) < -.5 * r
    print(round(float(t), 2), 'outer n', int(out_.sum()), 'inner wall n', int((~out_).sum()), 'front', r[fr & out_].mean().round(3), 'back', r[bk & out_].mean().round(3), 'top', r[up & out_].mean().round(3), 'under', r[dn & out_].mean().round(3), 'innerwall r', r[~out_].mean().round(3) if (~out_).any() else None)
k = keep; W = h.w
for t in np.arange(-.15, .16, .03):
    ax = d1 if t < 0 else d2; s = (v - e) @ ax; kk = keep & (np.abs(s - t) < .01); print(round(float(t), 2), {n: float(W[n][kk].mean().round(2)) for n in W if kk.any() and W[n][kk].mean() > .02})
