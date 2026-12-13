"""Shellfish festival toy (exploratory, not pre-registered).

Question: can the biggest spring low tides pay for gatherings of many bands,
and do those gatherings keep knowledge alive that scattered bands lose?

Tide: daily lowest daylight water level from the same harmonics as
models/tide_abm/tide.py (south Cape amplitudes, 34.2 S). Food on the shore is
earned: exposed reef = width x depth below an exposure level, shared among the
people standing on it. Nothing pays for meeting as such.

Each year the two deepest daylight low-tide windows (3 days each) are the
candidate gatherings. Arms:
  home      each band forages its own small reef in those windows
  festival  bands may walk to one big shared reef (go only if the food there,
            net of walking days lost, beat home last time they compared)
  inland    the same gathering at the same dates on an inland spot with no
            windfall (food = inland return); forced attendance, to price the
            meeting itself
Knowledge: M skills per band, each lost with prob p_loss per year (small,
isolated bands forget). When bands meet, each skill any of them holds passes
to each other band with prob tau. Outside gatherings, each pair of bands meets
by chance with prob c per year (all arms).
All numbers below are assumptions for a toy.
"""
import numpy as np, math, sys, json
D2R = math.pi / 180
SPEED = {'M2': 28.9841042, 'S2': 30.0, 'N2': 28.4397295, 'K2': 30.0821373,
         'K1': 15.0410686, 'O1': 13.9430356, 'P1': 14.9589314, 'Sa': 0.0410686}
AMP = {'M2': 0.72, 'S2': 0.38, 'N2': 0.16, 'K2': 0.10, 'K1': 0.06, 'O1': 0.04, 'P1': 0.02, 'Sa': 0.04}


def daily_daylight_low(years=19, lat=-34.2, step=0.5, spring_low_hour=9.0):
    t = np.arange(0, years * 365.25 * 24, step); D = t / 24.0
    s = 218.3165 + 13.17639648 * D; h = 280.4661 + 0.98564736 * D; p = 83.3535 + 0.11140353 * D
    T = (t % 24) * 15.0
    V = {'M2': 2*T+2*h-2*s, 'S2': 2*T, 'N2': 2*T+2*h-3*s+p, 'K2': 2*T+2*h, 'K1': T+h+90,
         'O1': T+h-2*s-90, 'P1': T-h-90, 'Sa': h}
    gS2 = 30 * spring_low_hour - 180
    g = {'M2': gS2-37, 'S2': gS2, 'N2': gS2-57, 'K2': gS2, 'K1': 0, 'O1': 0, 'P1': 0, 'Sa': 0}
    z = sum(AMP[k] * np.cos((V[k] - g[k]) * D2R) for k in AMP)
    per = int(24 / step); nd = len(t) // per
    z = z[:nd*per].reshape(nd, per); hr = np.arange(per) * step
    hd = h[::per][:nd]
    dec = np.arcsin(math.sin(23.44*D2R) * np.sin(hd*D2R))
    H = np.arccos(np.clip(-math.tan(lat*D2R) * np.tan(dec), -1, 1)) / D2R / 15
    day = (hr[None, :] >= 12 - H[:, None] + 1) & (hr[None, :] <= 12 + H[:, None] - 1)
    return np.where(day, z, 9).min(1)  # metres relative to mean level


ZDAY = daily_daylight_low()
YEARS_TIDE = len(ZDAY) // 365


def windows(year):
    """Two deepest 3-day windows in the year (at least 60 days apart)."""
    y = ZDAY[(year % YEARS_TIDE) * 365:(year % YEARS_TIDE) * 365 + 365]
    w = np.convolve(-y, np.ones(3), 'valid')
    a = int(np.argmax(w)); w2 = w.copy(); w2[max(0, a-60):a+60] = -1e9; b = int(np.argmax(w2))
    return [y[a:a+3], y[b:b+3]]


def food_on_reef(depths, width, people, z0=-0.55, k=40.0, q=1.0):
    """Food per person over a window: reef food per day = k*width*max(0,z0-z), capped at q per person-day."""
    if people <= 0:
        return 0.0
    tot = 0.0
    for z in depths:
        cap = k * width * max(0.0, z0 - z)
        tot += min(people * q, cap)
    return tot / people


def run(arm, seed=0, Y=400, B=10, N=25, M=20, p_loss=0.03, tau=0.5, c=0.02,
        G=12.0, walk=2.0, r_in=0.25, burn=100, home_w=1.0):
    rng = np.random.default_rng(seed)
    skills = np.ones((B, M), bool)
    go = np.ones(B, bool)  # festival bands start willing to try
    food, held, attend = [], [], []
    for yr in range(Y):
        skills &= rng.random((B, M)) > p_loss
        ftot = np.zeros(B)
        for depths in windows(yr):
            home = np.full(B, max(food_on_reef(depths, home_w, N), r_in * len(depths)))
            if arm == 'home':
                ftot += home; att = np.zeros(B, bool)
            elif arm == 'festival':
                att = go.copy()
                n = att.sum() * N
                fest = food_on_reef(depths, G, n) - walk * r_in * 2 if n else 0.0
                ftot += np.where(att, fest, home)
                # update willingness: compare festival per head with home (attenders learn the true value)
                if n:
                    go = np.where(att, fest >= home, go | (rng.random(B) < 0.2))
                else:
                    go = rng.random(B) < 0.2
            else:  # inland, forced
                att = np.ones(B, bool)
                ftot += r_in * 3 - walk * r_in * 2
            if att.sum() > 1:
                pool = skills[att].any(0)
                gain = (rng.random((B, M)) < tau) & pool[None, :] & att[:, None]
                skills |= gain
            attend.append(att.mean())
        # chance pairwise contact, all arms
        for i in range(B):
            for j in range(i+1, B):
                if rng.random() < c:
                    u = skills[i] | skills[j]
                    skills[i] |= u & (rng.random(M) < tau); skills[j] |= u & (rng.random(M) < tau)
        if yr >= burn:
            food.append(ftot.mean()); held.append(skills.mean())
    return dict(food=float(np.mean(food)), held=float(np.mean(held)),
                attend=float(np.mean(attend[2*burn:])) if arm != 'home' else 0.0)


def sweep(seeds=20):
    out = []
    for home_w in [0.0, 0.05, 0.15, 1.0]:
      for G in [3, 12, 40]:
        for walk in [0.5, 1, 2, 4]:
            for p_loss in [0.01, 0.03, 0.06]:
                row = dict(home_w=home_w, G=G, walk=walk, p_loss=p_loss)
                for arm in ['home', 'festival', 'inland']:
                    r = [run(arm, seed=s, G=G, walk=walk, p_loss=p_loss, home_w=home_w) for s in range(seeds)]
                    for kk in ['food', 'held', 'attend']:
                        v = np.array([x[kk] for x in r])
                        row[f'{arm}_{kk}'] = float(v.mean())
                        row[f'{arm}_{kk}_se'] = float(v.std(ddof=1) / math.sqrt(len(v)))
                out.append(row); print(json.dumps(row), flush=True)
    return out


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'quick':
        for arm in ['home', 'festival', 'inland']:
            print(arm, run(arm, seed=1))
    else:
        sweep()
