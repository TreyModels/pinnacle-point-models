import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import e1


def test_feff_bounds():
    assert e1.f_eff(0.9, 0.0) == 0.9
    assert e1.f_eff(0.9, 1.0) > e1.f_eff(0.9, 0.1) > 0.9
    assert e1.f_eff(0.9, 1.0) < 1.0


def test_L0_arm_is_unbundled_p22():
    import p22
    R, S = 10, 2
    o = e1.run_cell(R, S, 300, 5, 0)
    assert 'inst' in o
    fs = e1.fs_list()
    i = fs.index(0.9)
    assert o['inst'].shape == (300, len(fs))
    # same seeds, plain P22 run with f=0.9 gives the same ledger payoff
    o2 = p22.run_cell(R, S, 2.0, 15, 300, 5, [0.9], cell_id=0, survival=False)
    assert abs(o['inst'][:, i].mean() - o2['inst'][:, 0].mean()) < 0.05  # drift noise differs with nf


def test_more_fidelity_not_worse_at_long_R_food():
    o = e1.run_cell(300, 2, 60, 6, 1)
    fs = e1.fs_list()
    lo = o['inst'][:, fs.index(0.9)].mean()
    hi = o['inst'][:, fs.index(e1.f_eff(0.9, 1.0))].mean()
    assert hi >= lo - 0.02
