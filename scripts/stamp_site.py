"""Stamp site/*.html asset links with a content hash (?v=...), so a browser or CDN never pairs a new page with an
old cached script or data file. app.js reads the stamp from its own URL and adds it to every data request.
Run by build_data.py; safe to run on its own."""
import glob, hashlib, os, re

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
files = sorted(glob.glob(os.path.join(SITE, 'data', '*.json'))) + [os.path.join(SITE, f) for f in ('app.js', 'style.css', 'zh/i18n.js')]
h = hashlib.sha1(b''.join(open(f, 'rb').read() for f in files)).hexdigest()[:8]
for page in ('index.html', 'zh/index.html'):
    p = os.path.join(SITE, page); s = open(p).read()
    s = re.sub(r'(href|src)="((?:\.\./)?(?:style\.css|app\.js)|i18n\.js)(\?v=[0-9a-f]+)?"',
               lambda m: f'{m.group(1)}="{m.group(2)}?v={h}"', s)
    open(p, 'w').write(s)
print('stamped site pages with v=' + h)
