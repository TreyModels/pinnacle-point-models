s=open('costcore.py').read().replace('if decay>0:', '''if decay<0:
            # Fund equal upkeep for all held skills before learning. Any shortfall causes proportional loss risk.
            for i in range(N):
                total=fee*popcount64(held[i])
                if total>A:
                    for j in range(M):
                        if held[i] & (1<<j) and np.random.random() < -decay*(1.-A/total): held[i]&=~(1<<j)
        if decay>0:''')
open('extra_core.py','w').write(s)
s=open('cost.py').read().replace('from costcore','from extra_core').replace('1732001,1732101','1734001,1734101').replace("'cost.csv'","'extra.csv'")
s=s[:s.index('cases=')]+"""cases={'low':(3.,.005,6.),'mid':(3.,.01,6.),'overload':(5.,-.25,6.),'highoverload':(8.,-.25,6.)}
"""+s[s.index('def run'):]
s=s[:s.index('jobs=')]+ 'jobs='+s[s.index('[(n,c,s)'):]
s=s.replace("cases.get(case,cases['base'])","cases[case]")
open('extra_run.py','w').write(s)
