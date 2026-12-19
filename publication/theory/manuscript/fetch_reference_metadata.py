import json,urllib.request,urllib.parse,concurrent.futures
from pathlib import Path
p=Path(__file__).with_name('reference_metadata.json');data=json.loads(p.read_text());ids=['10.1109/18.481781','10.1371/journal.pone.0018239','10.1017/ehs.2020.19','10.1098/rstb.2016.0428','10.1016/j.jtbi.2019.04.013','10.1016/j.tics.2016.07.002','10.1073/pnas.2530750123','10.1007/s10539-026-10024-w','10.7183/0002-7316.76.3.547','10.1038/nature11660','10.1371/journal.pone.0191071','10.1126/sciadv.aax5913']
def get(d):
 try:return d,json.load(urllib.request.urlopen(urllib.request.Request('https://api.crossref.org/works/'+urllib.parse.quote(d,safe='/'),headers={'User-Agent':'Bibliographic verification'}),timeout=10))['message']
 except Exception as e:print(d,e);return d,{'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as e:
 for d,r in e.map(get,ids):
  if 'error' not in r:data[d]=r
p.write_text(json.dumps(data,ensure_ascii=False,indent=2))
