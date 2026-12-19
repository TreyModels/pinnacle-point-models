"""Residence choice for rev P13. Each week a band camps on the shore or inland (1 h walk), from real Mossel Bay tide gains.
Shore camp: watch the water (shellfish gain at d=0) but inland foods fall by q (water, plants, game further away) [A].
Inland camp: full inland foods (seasonal, peak late winter if a>0) [A], plus whatever coastal trips the band's forecasting tier earns.
Moving costs cm of a week's food [A]. The band picks the camp it EXPECTS to be better, and expectations depend on knowledge:
  none: remembers the last shore week it saw; moon count: average shore week by moon phase;
  moon+season: by moon phase and season; all four pieces: knows the coming week.
Nothing says they must settle, move with the tides, or move with the seasons."""
import numpy as np, json
D=json.load(open('daily_res.json'))
LUN=np.array(D['lunar']); SEA=np.array(D['season']); NW=len(LUN)//7; NY=NW//52
def wk(a): a=np.asarray(a,float); return a[:NW*7].reshape(NW,7).mean(1)
PH=(LUN[3:NW*7:7]%15)//4          # moon phase bin of each week (0 ~ spring, 3 ~ late neap)
SE=SEA[3:NW*7:7]
class Res:
    def __init__(s,ratio,B,q=0.25,a=0.25,cm=0.05,rng=None,I=1.0,sd=0.0,noshore=False,seed=0,Y=5000,shock_R=0,shock_D=0,shock_cut=0.0,payoff='typed',coast_shock=0.0):
        g=D[ratio]; s.W0=wk(g['shore_live'])*(0 if noshore else 1)
        s.IN={'none':wk(g['in_live']),'shift':wk(g['in_yesterday']),'moon':wk(g['in_learned']),'ms':wk(g['in_learned']),
              'full':0.9*wk(g['in_perfect'])+0.1*wk(g['in_learned'])}
        s.IN['ms']=0.5*wk(g['in_perfect'])+0.5*wk(g['in_learned'])
        if payoff!='typed':   # earned inland trip pay-offs (earned.py); same days as daily_res.json. prophet.code() has no
            # moon+shift tier, so 'moon' here is the moon-only choice; the shore camp (watching the water) is unchanged.
            E=json.load(open({'earned':'earned_gain.json','earnedcal':'earned_gain.json','earned0':'earned_gain_eye0.json'}[payoff]))['series'][ratio]
            s.IN={'none':wk(E['none']),'shift':wk(E['shift']),'moon':wk(E['moon']),'ms':wk(E['ms']),'full':wk(E['full'])}
        if noshore: s.IN={k:0*v for k,v in s.IN.items()}
        r=np.random.default_rng(seed+77); s.shock=1+sd*r.standard_normal(max(Y,5000)+1)
        s.insh=np.zeros(len(s.shock),bool)
        if shock_R>0 and shock_cut!=0:      # abrupt multi-century inland shocks; coast unaffected
            t0=int(r.exponential(shock_R))
            while t0<len(s.shock):
                s.insh[t0:t0+int(shock_D)]=True; t0+=int(shock_D)+int(r.exponential(shock_R))
            s.shock[s.insh]*=(1-shock_cut)   # yearly inland hunting/scavenging/plant shock, shared by all bands
        s.coast_shock=coast_shock
        s.exposure=np.zeros(B)
        s.I=I
        s.full_exact=payoff!='earnedcal'   # 'earnedcal': a full holder expects the shore week from moon phase and season, not the actual week
        s.sin=1+a*np.cos(2*np.pi*(SE-3.5)/6.0); s.q=q; s.cm=cm
        s.loc=np.zeros(B,int); s.last=np.full(B,s.W0.mean())   # 0 inland, 1 shore
        # what knowledge lets you expect (means over all weeks: a fair stand-in for years of watching)
        s.m_ph=np.array([s.W0[PH==k].mean() for k in range(4)])
        s.m_phse={(k,e):s.W0[(PH==k)&(SE==e)].mean() for k in range(4) for e in range(6)}
        s.in_ph={t:np.array([v[PH==k].mean() for k in range(4)]) for t,v in s.IN.items()}
        s.weeks=0; s.shore=0; s.moves=0; s.sp=[0,0]; s.np_=[0,0]; s.su=[0,0]; s.wi=[0,0]
    t=0
    def year(s,b,code,y):
        tot=0.0
        for j in range(52):
            w=(y%NY)*52+j; sin=s.sin[w]*s.I*max(0.2,s.shock[s.t])
            if code=='full' and s.full_exact: e0=s.W0[w]; e1=s.IN[code][w]
            elif code=='full': e0=s.m_phse[(PH[w],SE[w])]; e1=s.in_ph[code][PH[w]]
            elif code=='ms': e0=s.m_phse[(PH[w],SE[w])]; e1=s.in_ph[code][PH[w]]
            elif code=='moon': e0=s.m_ph[PH[w]]; e1=s.in_ph[code][PH[w]]
            else: e0=s.last[b]; e1=s.in_ph[code][PH[w]]
            coast_factor=1-s.coast_shock*int(s.insh[s.t])
            v_sh=(1-s.q)*sin+e0*coast_factor; v_in=sin+e1*coast_factor
            want=1 if v_sh>v_in else 0
            if want!=s.loc[b]:
                gain_sw=abs(v_sh-v_in)
                if gain_sw>s.cm: s.loc[b]=want; tot-=s.cm; s.moves+=1
            if s.loc[b]==1:
                f=(1-s.q)*sin+s.W0[w]*coast_factor; s.last[b]=s.W0[w]
                if s.W0[w]*coast_factor>0: s.exposure[b]+=1/52
            else:
                f=sin+s.IN[code][w]*coast_factor
                if s.IN[code][w]*coast_factor>0: s.exposure[b]+=1/52
            tot+=f-1.0
            s.weeks+=1; s.shore+=s.loc[b]
            sp=PH[w]==0; (s.sp if sp else s.np_)[0]+=s.loc[b]; (s.sp if sp else s.np_)[1]+=1
            if SE[w] in (0,1): s.su[0]+=s.loc[b]; s.su[1]+=1
            if SE[w] in (3,4): s.wi[0]+=s.loc[b]; s.wi[1]+=1
        return tot/52
    def summary(s,years,B):
        r=lambda a: a[0]/max(1,a[1])
        return dict(shore_share=s.shore/max(1,s.weeks),moves_per_year=s.moves/max(1,years*B),
                    shore_spring=r(s.sp),shore_neap=r(s.np_),shore_summer=r(s.su),shore_winter=r(s.wi))
