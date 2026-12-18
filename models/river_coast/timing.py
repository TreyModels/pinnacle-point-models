"""Does counting pay? Capture efficiency of a timing cue: eff = E[exp(-err^2 / (2 w^2))] = w / sqrt(w^2 + sd^2).
Nile: stranding/spawning window half-width w = 7 days; flood onset jitter 10 days; cues river, star, moon, none.
Coast: spring-tide window half-width 1 day; walk 2 days; local tide watching gives 1 day notice; moon counting.
All numbers are typed-in assumptions. Usage: python timing.py"""
import numpy as np
rng = np.random.default_rng(5)

def eff(sd, w, n=200000):
    return float(np.mean(np.exp(-(rng.standard_normal(n) * sd) ** 2 / (2 * w * w))))

def nile(jit=10.0, w=7.0):
    return {'river': (eff(2.0, w), 0.3), 'star': (eff(np.hypot(jit, 1.0), w), 0.2), 'moon': (eff(np.hypot(jit, 3.0), w), 0.5),
            'none': (min(1.0, 2 * w / 100.0), 0.0)}

def coast(w=1.0, walk=2.0, notice=1.0):
    late = max(0.0, walk - notice)
    return {'local': (eff(np.hypot(1.0, late), w), 0.2), 'moon': (eff(0.5, w), 0.5)}

if __name__ == '__main__':
    n = nile(); c = coast()
    print('nile', {k: (round(a, 3), b) for k, (a, b) in n.items()}); print('coast', {k: (round(a, 3), b) for k, (a, b) in c.items()})
    print('\nNet gain of moon counting over the free local cue, in days a person a year, by windfall size W (days a year at full capture)')
    print('W | Nile (moon - river) | Nile (star - river) | Coast (moon - local)')
    for W in (1, 2, 4, 8, 16):
        print(W, round(W * (n['moon'][0] - n['river'][0]) - (n['moon'][1] - n['river'][1]), 2), round(W * (n['star'][0] - n['river'][0]) - (n['star'][1] - n['river'][1]), 2),
              round(W * (c['moon'][0] - c['local'][0]) - (c['moon'][1] - c['local'][1]), 2))
    print('\nNile counting vs flood onset jitter (W = 4): moon - river gain')
    for j in (0, 1, 2, 4, 6, 10, 15):
        nn = nile(j); print(j, round(4 * (nn['moon'][0] - nn['river'][0]) - (nn['moon'][1] - nn['river'][1]), 2))
    print('\nCoast: counting gain (W = 4) vs walk days (notice 1)')
    for wk in (0.5, 1, 2, 3, 4):
        cc = coast(walk=wk); print(wk, round(4 * (cc['moon'][0] - cc['local'][0]) - (cc['moon'][1] - cc['local'][1]), 2))
