"""P20 post-hoc ablation (NOT pre-registered; added 12 Dec 2026 after seeing the Mac third of the grid).
Shared world, nutrition 0, cult off, seeds 1-13: (a) menses cannot be solved by counting from a moon sign;
(b) also not by reading the moon. Usage: python posthoc_p20.py OUT.jsonl [FIRST_SEED LAST_SEED]; seeds 14-26 were added at 07:17 UTC on the idle Mac."""
import sys, json, multiprocessing as mp
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p20
def one(t):
    o = p20.run(**{k: v for k, v in t.items() if k != 'cell'}); o.pop('params', None); o['task'] = t; return o
if __name__ == '__main__':
  T = []
  lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, 13)
  for s in range(lo, hi + 1):
    T.append(dict(cell='abl_nomoon', arm='shared', m_moon=False, seed=s))
    T.append(dict(cell='abl_nomoon_nosign', arm='shared', m_moon=False, m_sign=False, seed=s))
  with mp.Pool(4) as pool, open(sys.argv[1], 'a') as f:
    for o in pool.imap(one, T):
        f.write(json.dumps(o) + '\n'); f.flush()
