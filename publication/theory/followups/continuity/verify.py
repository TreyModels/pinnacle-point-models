"""Compare complete history files to a separate snapshot of the reference run."""
from pathlib import Path
import sys
import pandas as pd
here=Path(__file__).resolve().parent
ref=Path(sys.argv[1]).resolve()
assert ref!=here
files={'main/timing':1200,'main/scarcity':16800,'main/matched':1500,'lineages/runs':400,
       'controls/adult_worlds':9600,'controls/exception':1200,'stress/stress':5400}
for folder in ['engines','engines/process','engines/process/cost40']:
    files[folder+'/runs']=2400
for b in [50,75,100,150,200]:
    files[f'grid/b{b}']=4000
    files[f'grid/m{b}']=2400
for name,n in files.items():
    path=name+'.csv'
    a,b=[pd.read_csv(root/path) for root in (here,ref)]
    assert len(a)==n,(path,len(a))
    pd.testing.assert_frame_equal(a,b,rtol=1e-9,atol=1e-10,obj=path)
    print(path,n)
print(sum(files.values()),'reference rows matched')
