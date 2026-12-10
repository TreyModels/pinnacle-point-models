import json, itertools, multiprocessing as mp
from prov import run
G=list(itertools.product((1.5,2.25,3.0,4.5),(0.0,0.5,1.0)))
def f(a):
    s,d=a; return a, run(d=d,s=s), run(d=d,s=s,series=True)
if __name__=='__main__':
    with mp.Pool(2) as p: R=p.map(f,G)
    ser={}; summ={}
    print('ratio walk | live yest learned perfect (share of daily food) | perfect-live learned-live')
    for (s,d),o,S in R:
        for k,v in S.items(): ser['s%.2f_d%.1f_%s'%(s,d,k)]=v
        summ['s%.2f_d%.1f'%(s,d)]=o; m={k:o[k]['mean']/8 for k in o}
        print('%.2f %.1f | %+.3f %+.3f %+.3f %+.3f | %+.3f %+.3f'%(s,d,m['live'],m['yesterday'],m['learned'],m['perfect'],m['perfect']-m['live'],m['learned']-m['live']))
    json.dump(ser,open('series2.json','w')); json.dump(summ,open('rerun_s.json','w'))
