"""Popo's reduced parts as plain arrays (QA/Snail/popo.npz). Run again whenever her joints or parts change. run.ps1 unpack.py"""
import sys; from pathlib import Path
root = Path(__file__).resolve().parents[2]; a = sys.argv[sys.argv.index('--') + 1:]; sys.path[:0] = [str(root / (a[0] if a else 'Tools/Popo'))]
from build import *
(root / 'QA/Snail').mkdir(parents=True, exist_ok=True); P = assemble(); out = {}
for k in ('body', 'hoodie', 'crest', 'shoes'):
    m = P[k]; out[k + '_v'], out[k + '_f'], out[k + '_n'] = m.v, m.f, m.n; names = sorted(m.w); out[k + '_b'] = np.array(names); out[k + '_w'] = np.stack([m.w[b] for b in names], 1) if names else np.zeros((len(m.v), 0), F)
out['crest_loose'] = P['crest'].mask['loose']; out['joints'] = np.array(list(J)); out['at'] = np.stack([J[k] for k in J]); np.savez(root / 'QA/Snail/popo.npz', **out)
for k in ('body', 'hoodie', 'crest', 'shoes'): v = out[k + '_v']; print(k, len(v), len(out[k + '_f']), v.min(0).round(3), v.max(0).round(3))
for k in J: print(k, J[k].round(3))
