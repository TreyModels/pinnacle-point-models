s=open('controls.py').read().split('def run(n):')[0]
s=s.replace('limit, noise,','limit, noise, fee, decay, switch,').replace('    for y in range(years):','''    last=np.full(N,-1,np.int64)
    output=np.zeros(2)
    for y in range(years):
        if decay>0:
            for i in range(N):
                for j in range(M):
                    if held[i] & (1<<j) and np.random.random()<decay: held[i]&=~(1<<j)
''').replace('            left = A + bonus','''            left = max(0.,A + bonus-fee*popcount64(held[i]))
            bonus=min(left,bonus)''').replace('                    tgt[i] = j','''                    if last[i]>=0 and last[i]!=j:
                        left=max(0.,left-switch)
                        bonus=min(left,bonus)
                    last[i]=j
                    tgt[i] = j''').replace('                birth[i] = y + 1','                last[i]=-1\n                birth[i] = y + 1')
s=s.replace('            collective_late_sum += float(capable)','''            # Each worker divides one work unit evenly among skills; a single skill gets an optional 50% premium.
            supply=np.zeros(M)
            enhanced=np.zeros(M)
            for h in held:
                pc=popcount64(h)
                if pc:
                    for j in range(M):
                        if h&(1<<j):
                            supply[j]+=1./pc
                            enhanced[j]+=(1.5 if pc==1 else 1.)/pc
            output[0]+=np.min(supply)
            output[1]+=np.min(enhanced)
            collective_late_sum += float(capable)''').replace('continuous,latecont))','continuous,latecont,output/(years//2)))')
open('costcore.py','w').write(s)
