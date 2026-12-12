"""Print markdown tables from results/p18_mc.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import dig as D

R = json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'results', 'p18_mc.json')))
pc = lambda x: f'{100 * x:.0f}%'
f1 = lambda x: 'n/a' if x is None else f'{x:+.1f}'
NAMES = dict(a='(a) continuous', b='(b) patchy, never lost', c='(c) true flickers', d='(d) late onset')

print('## Verdict statistic: share of records with 2+ apparent gaps of 5+ kyr\n')
print('| history | P2 mid effort, others drawn (primary) | P2 all-mid baseline | 1+ gap | P2, no negative needed (S1) | '
      'P2, 3+ negatives from 2+ sites (S2) | mean gaps | layers | positive layers | no find at all |')
print('|---|---|---|---|---|---|---|---|---|---|')
for k in 'abcd':
    v, b = R['verdict'][k], R['baseline'][k]
    print(f"| {NAMES[k]} | {pc(v['P2'])} | {pc(b['P2'])} | {pc(v['P1'])} | {pc(v['P2_s1'])} | {pc(v['P2_s2'])} | "
          f"{v['mean_gaps']:.2f} | {v['layers']:.0f} | {v['pos_layers']:.0f} | {pc(v['no_find'])} |")

print('\n## Four dates: bias in kyr (observed minus true; negative = looks too young). Median [10th, 90th]; share defined\n')
print('| history | possible | first seen | last gap | common |')
print('|---|---|---|---|---|')
for k in 'abcd':
    cells = []
    for d in ('possible', 'first_seen', 'last_gap', 'common'):
        x = R['verdict'][k]['dates'][d]
        cells.append(f"{f1(x['median'])} [{f1(x['p10'])}, {f1(x['p90'])}]; {pc(x['defined'])}")
    print(f"| {NAMES[k]} | " + ' | '.join(cells) + ' |')

print('\n## True flickers (c): what the dig shows\n')
print('| true gaps | records | P2 | 1+ apparent gap |')
print('|---|---|---|---|')
for K, v in R['c_by_K'].items():
    print(f"| {K} | {v['n']} | {pc(v['P2'])} | {pc(v['P1'])} |")
print('\n| mean true gap length (kyr) | records | P2 | mean apparent gaps |')
print('|---|---|---|---|')
for L, v in R['c_by_len'].items():
    print(f"| {L} | {v['n']} | {pc(v['P2'])} | {v['mean_obs_gaps']:.2f} |")

print('\n## One at a time (others at mid): P2 for (a) / (b)\n')
print('| parameter | min | 25% | mid | 75% | max |')
print('|---|---|---|---|---|---|')
for n, row in R['oat'].items():
    cells = [f"{r['value']:.3g}: {pc(r['P2_a'])} / {pc(r['P2_b'])}" for r in row]
    print(f'| {n} | ' + ' | '.join(cells) + ' |')

print('\n## Global sensitivity (all parameters drawn, effort included)\n')
for k in 'ab':
    g = R['global'][k]
    print(f"\n{NAMES[k]}: overall P2 {pc(g['P2'])} (n={g['n']})\n")
    print('| parameter | first-order index | P2 in lowest bin | P2 in highest bin |')
    print('|---|---|---|---|')
    for n, v in sorted(g['index'].items(), key=lambda kv: -kv[1]['S1']):
        print(f"| {n} | {v['S1']:.3f} | {pc(v['low_bin'])} | {pc(v['high_bin'])} |")

print('\n## Discrimination grid (layers 14 per site; other parameters drawn)\n')
print('| sites | volume x mid | correct calls (linear) | (quadratic) | AUC | continuous called right: a / b | '
      'flickers called right | rule "2+ gaps" | P2 (a) | P2 (b) | P2 (c) |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
for d in R['grid']:
    print(f"| {d['n_sites']} | {d['vol_mult']} | {pc(d['bal_acc'])} | {pc(d['quad_bal_acc'])} | {d['auc']:.2f} | "
          f"{pc(d['hit_a'])} / {pc(d['hit_b'])} | {pc(d['hit_flicker'])} | {pc(d['rule2gaps_bal_acc'])} | "
          f"{pc(d['P2_a'])} | {pc(d['P2_b'])} | {pc(d['P2_c'])} |")
for key, lab in (('layers_axis', 'layers_med'), ('date_axis', 'date_err')):
    print(f'\n### Axis: {lab} (mid effort otherwise)\n')
    print(f'| {lab} | correct (linear) | (quadratic) | P2 (a) | P2 (b) | P2 (c) |')
    print('|---|---|---|---|---|---|')
    for d in R[key]:
        print(f"| {d[lab]} | {pc(d['bal_acc'])} | {pc(d['quad_bal_acc'])} | {pc(d['P2_a'])} | {pc(d['P2_b'])} | "
              f"{pc(d['P2_c'])} |")
print('\n### Extreme cells (added after smoke run)\n')
print('| sites | volume x mid | layers | dating error | correct (linear) | (quadratic) | P2 (a) | P2 (b) | P2 (c) |')
print('|---|---|---|---|---|---|---|---|---|')
for d in R['extreme']:
    print(f"| {d['n_sites']} | {d['vol_mult']} | {d['layers_med']} | {d['date_err']} | {pc(d['bal_acc'])} | "
          f"{pc(d['quad_bal_acc'])} | {pc(d['P2_a'])} | {pc(d['P2_b'])} | {pc(d['P2_c'])} |")
print(f"\nRun time {R['elapsed_s'] / 60:.1f} min, scale {R['scale']}.")
