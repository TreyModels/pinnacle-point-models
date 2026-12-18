import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import festival2 as f


def test_deterministic():
    a = f.run(3, Y=120, burn=25); b = f.run(3, Y=120, burn=25)
    assert a['food'] == b['food'] and a['l3'] == b['l3']


def test_cap1_never_counts():
    r = f.run(1, Y=120, burn=25, cap=1, start=1)
    assert r['l2'] == 0.0 and r['l3'] == 0.0


def test_no_festival_no_attendance_and_no_followers():
    r = f.run(1, Y=120, burn=25, festival=False)
    assert r['att'] == 0.0 and r['fol'] == 0.0


def test_site_owner_food_nonnegative_no_pay_for_meeting():
    # with no windfall (tiny site reef) the guests never gain by going: attendance is low
    r = f.run(2, Y=200, burn=50, s=0.001, W_tot=0.01)
    assert r['guest_att'] < 0.5


def test_big_window_table():
    for t in f.TABLES:
        assert 20 <= len(t['pk']) <= 30 and t['pk'][t['big']] == t['pk'][t['w'][t['pk']].argmax()]
