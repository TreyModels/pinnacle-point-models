"""Post-primary targeted stress test. The pre-specified naming grid began at chance q=.2;
these deliberately anti-informative channels assess confident errors directly. New 52001–52500 seeds.
"""
import json
from cues import infer,candidates,OUT

def main():
    fn=OUT/'cue_extension_worlds.jsonl';space=candidates(4,5)
    cfg=[('misleading_q0',[(0,1,0.),(1,1,0.)]),('misleading_q05',[(0,1,.05),(1,1,.05)]),('conflict_misleading',[(0,1,.8),(0,1,.05),(1,1,.8),(1,1,.05)])]
    done={(x['config'],x['seed']) for line in fn.read_text().splitlines() if (x:=json.loads(line))} if fn.exists() else set()
    with fn.open('a') as f:
        for name,ch in cfg:
            for s in range(52001,52501):
                if (name,s) in done:continue
                row=infer(4,5,ch,s,space);f.write(json.dumps(dict(config=name,status='complete',**row))+'\n')
if __name__=='__main__':main()
