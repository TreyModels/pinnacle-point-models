from costcore import *
cases={'base':(0.,0.,0.),'refresh':(3.,0.,0.),'decay':(0.,.03,0.),'switch':(0.,0.,6.),'combined':(3.,.03,6.),'severe':(6.,.08,12.)}
def run(job):
    n,case,start=job
    rows=[]
    check=case=='check'
    for seed in range(start,start+10):
        u=np.random.default_rng([seed,935]).random((1000,n))
        for t in (0,10):
            for l in ([-1,0,6] if check else [-1,1,2,3,6]):
                args=(6,4,2 if l<0 else 0,u,seed,t,QJ_REF,calibrated_adult_survival(t,QJ_REF,TARGET_LIFETIME),int(t>0),max(0,l),0.)
                v=core(*args,*cases.get(case,cases['base']))
                assert v[3]<=v[1] and v[7]<=v[5]<=v[9] and v[13]>=v[12]-1e-9
                rows.append([case,n,l,t,seed,*v[[1,3,5,7,9,11,12,13]]])
    return rows
if __name__=='__main__':
    jobs=[(n,'check',s) for n in (25,40,50) for s in range(1733001,1733201,10)]+[(n,c,s) for n in (25,40) for c in cases for s in range(1732001,1732101,10)]
    run(jobs[0])
    with open('cost.csv','w') as f,ProcessPoolExecutor(7) as pool:
        w=csv.writer(f);w.writerow('case people cap youth seed available adult_available continuous adult_continuous late adult_late output premium'.split())
        for rows in pool.map(run,jobs):w.writerows(rows);f.flush()
