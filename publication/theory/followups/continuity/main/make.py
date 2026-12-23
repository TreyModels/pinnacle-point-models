from pathlib import Path
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
s=Path('shift.py').read_text()
edit('regime: int, mortality_age','dose, regime: int, mortality_age')
edit('    for y in range(years):','    ledger=np.zeros(10)\n    for y in range(years):')
edit('bonus = A if bonus_on','bonus = dose if bonus_on')
edit('            left = max','''            track = 0<=birth[i]<=years-20
            if track and bonus>0:
                ledger[1]+=bonus
                if held[i]!=0: ledger[2]+=bonus
                elif gone[i]!=0: ledger[3]+=bonus
            left = max''')
edit('                bonus -= sub','''                if track and sub>0:
                    ledger[4]+=sub
                    if mult>1: ledger[5]+=sub
                    elif not any_holder(held, 1<<j): ledger[6]+=sub
                bonus -= sub''')
edit('                if needed <= allowed + 1e-10:', '''                if needed <= allowed + 1e-10:
                    if track:
                        ledger[7]+=1
                        if age[i]<10: ledger[8]+=1
                        if not any_holder(held,1<<j): ledger[9]+=1''')
edit('                births += 1.0','                births += 1.0\n                if y+1<=years-20:ledger[0]+=1')
edit('latecont,output/(years//2)','latecont,output/(years//2),ledger')
edit('@njit(cache=True)\ndef core(','''@njit(cache=True)
def any_holder(held,bit):
    for h in held:
        if h&bit: return True
    return False

@njit(cache=True)
def core(''')
Path('ledger.py').write_text(s)
s=Path('expanded.py').read_text()
edit('regime: int, mortality_age','mode, errors, regime: int, mortality_age')
edit('    for y in range(years):','''    snapshots=np.empty((11,N),np.int64)
    for k0 in range(11): snapshots[k0,:]=held
    for y in range(years):
        snapshots[y%11,:]=held''')
edit('                                for h in held: num+=(h>>b)&1','''                                for h in held: num+=(h>>b)&1
                                num=observe(mode,num,snapshots,held,y,i,b,errors)''')
edit('                        assigned[i] = pick_scarcest_module(holders, M, ties)','''                        perceived=holders.copy()
                        for b in range(M):
                            perceived[b]=observe(mode,holders[b],snapshots,held,y,i,b,errors)
                        assigned[i] = pick_scarcest_module(perceived, M, ties)''')
edit('@njit(cache=True)\ndef core(','''@njit(cache=True)
def observe(mode,num,snapshots,held,y,i,b,errors):
    if mode==0:return num
    if mode==-1:return 0
    if mode==-2:return max(0,num+errors[y,i,b])
    count=0
    if mode==-3:
        for h in range(8):count+=(held[(i+h)%len(held)]>>b)&1
    else:
        for h in snapshots[max(0,y-mode)%11]:count+=(h>>b)&1
    return count

@njit(cache=True)
def core(''')
Path('info.py').write_text(s)
