"""Splits the crest into petals, feelers and curl. Plain Python with scipy."""
import numpy as np, sys
from pathlib import Path
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import dijkstra
root = Path(__file__).resolve().parents[2]; D = root / 'QA/Popo'
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
d = np.load(D / f'CRS_Popo_{seed}.npz'); v = d['v'].astype(float); f = d['f']; n = len(v)
e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.unique(np.sort(e, 1), axis=0)
L = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
A = coo_matrix((np.r_[L, L], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
W = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); W = diags(1 / np.maximum(np.asarray(W.sum(1)).ravel(), 1)) @ W
def smooth(x, k):
    for _ in range(k): x = .5 * x + .5 * (W @ x)
    return x
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
C = np.array([0, .10, -.05]); r = v - C
# petals: how far a point sticks out of its smoothed surroundings, measured down the fall line
low = smooth(v, 130); disp = v - low; h = np.hypot(r[:, 0], r[:, 1])
fall = np.column_stack([r[:, 0] / np.maximum(h, .1) * .55, r[:, 1] / np.maximum(h, .1) * .55, np.full(n, -.85)]); fall /= np.linalg.norm(fall, axis=1)[:, None]
score = smooth((disp * fall).sum(1), 14)
feel = np.zeros(n); side = np.zeros(n)
for s, base, tip in ((1, (.585, .055, .43), (.769, .111, .821)), (-1, (-.560, .055, .45), (-.685, .055, .839))):
    base, tip = np.array(base), np.array(tip); ax = tip - base; l = np.linalg.norm(ax); ax /= l; t = (v - base) @ ax / l; q = np.linalg.norm(v - base - (t * l)[:, None] * ax, axis=1)
    m = (q < .235 + .13 * st(.15, .5, t)) & (t > -.05); feel = np.where(m, np.clip(t, 0, 1.02), feel); side = np.where(m, s, side)
# curl: everything above the crown in the middle, then along the spiral to its inner end
near = (abs(v[:, 0]) < .46) & (v[:, 2] > .55) & (v[:, 1] < .30) & (feel == 0)
cand = np.flatnonzero(near & (np.linalg.norm(v - np.array([.150, -.16, .76]), axis=1) < .10)); end = cand[np.argmax((disp[cand] ** 2).sum(1))]
g = dijkstra(A, indices=end, limit=3); curl = np.where(near, st(.56, .92, v[:, 2]), 0); curl = smooth(curl, 6)
print('end', v[end].round(3), 'score', np.percentile(score, [50, 80, 90, 95, 99]).round(4))
body_ = (feel == 0) & (curl < .02)
cream = st(.003, .047, score) * body_
cream = np.maximum(cream, np.where(feel > 0, st(.42, .78, feel), 0)); cream = np.maximum(cream, st(.62, .16, g) * near)
inner = (np.linalg.norm(r * [1.05, 1, 1.05], axis=1) < .66)          # the hollow side
cream = smooth(cream, 5)
loose = st(.52, 1.02, np.linalg.norm(r * [1, .95, .92], axis=1)) * st(.45, -.35, v[:, 2]) * (1 - (feel > 0)); loose = np.maximum(loose, st(.0, .06, score) * body_ * .8); loose = smooth(loose, 10)
np.savez(D / 'crest_mask.npz', cream=cream, feel=feel, side=side, curl=curl, loose=loose, inner=inner, seed=seed)
