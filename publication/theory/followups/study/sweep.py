from controls import *
def one(job):
    M,k,p=job
    n=M*p
    rows=[]
    for seed in range(1731001,1731041):
        u=np.random.default_rng([seed,935]).random((1000,n))
        for t in [0,10]:
            v=core(M,k,2,u,seed,t,QJ_REF,calibrated_adult_survival(t,QJ_REF,TARGET_LIFETIME),int(t>0),0,0.)
            rows.append([M,k,n,t,seed,*v[[1,3,5,7,9,11]]])
    return rows
if __name__=='__main__':
    jobs=[(m,k,p) for m in (2,4,6,8,10,12,16,20) for k in (3,4,5) for p in ([5,10] if k==5 else [3,5,7,9,11,13])]
    one(jobs[0])
    with open('sweep.csv','w') as f,ProcessPoolExecutor(8) as pool:
        w=csv.writer(f);w.writerow('skills steps people youth seed available adult_available continuous adult_continuous late adult_late'.split())
        for rows in pool.map(one,sorted(jobs,key=lambda j:-j[0]*j[2])):w.writerows(rows);f.flush()
