from pathlib import Path
for name in ('expanded','shift'):
 s=Path(name+'.py').read_text()
 def edit(a,b):
  global s
  assert s.count(a)==1,(name,a,s.count(a))
  s=s.replace(a,b)
 edit('    gone = np.zeros(N, np.int64)','''    ancestry = np.zeros((N, M), np.int64)
    for i in range(N):
        for j in range(M):
            if held[i] & (1 << j): ancestry[i,j] = np.int64(1) << i
    exp = np.zeros(N, np.int64)
    inherited = np.zeros(N, np.int64)
    metrics = np.zeros(10, np.float64)
    prev_post = np.zeros(M, np.int64)
    gone = np.zeros(N, np.int64)''')
 edit('                    tgt[i] = j\n                    effort[i]', '                    tgt[i] = j\n                    exp[i] = 0\n                    inherited[i] = 0\n                    effort[i]')
 edit('                        mult = m\n                        used_teaching', '                        mult = m\n                        exp[i] += 1\n                        inherited[i] |= ancestry[teacher,j]\n                        used_teaching')
 edit('                    held[i] |= bit\n                    tgt[i] = -1','''                    held[i] |= bit
                    ancestry[i,j] = inherited[i]
                    metrics[0] += 1
                    metrics[1] += exp[i] > 0
                    metrics[2] += exp[i] == 0
                    metrics[3] += inherited[i] != 0
                    metrics[4] += exp[i]
                    tgt[i] = -1''')
 edit('        # Mortality & replacement (order-invariant holder counts for specialist_needed)','''        for j in range(M):
            now = 0
            founder_now = 0
            for i in range(N):
                if held[i] & (1 << j):
                    now += 1
                    if ancestry[i,j] != 0: founder_now += 1
            metrics[5] += now == 0
            metrics[6] += founder_now == 0
            if y > 0 and prev_post[j] == 0 and now > 0: metrics[9] += 1
        # Mortality & replacement (order-invariant holder counts for specialist_needed)''')
 edit('                held[i] = 0\n                gone[i]', '                held[i] = 0\n                for j in range(M): ancestry[i,j] = 0\n                gone[i]')
 edit('        if n_died > 0 and arch != 0:', '''        for j in range(M):
            survivors = 0
            for i in range(N):
                if held[i] & (1 << j): survivors += 1
            prev_post[j] = survivors
            metrics[7] += survivors == 0
            metrics[8] += survivors == 0 and holders[j] > 0
        if n_died > 0 and arch != 0:''')
 edit('return np.concatenate((scores/(years//2),continuous,latecont,output/(years//2)))','return np.concatenate((scores/(years//2),continuous,latecont,output/(years//2),metrics))')
 Path('tracked_'+name+'.py').write_text(s)
