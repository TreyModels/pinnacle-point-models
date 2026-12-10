"""Assemble abm.html (single-file artifact) from src/. Run: python3 build.py"""
import os
b = os.path.dirname(os.path.abspath(__file__)) + '/src/'
head = open(b + 'head.html').read(); body = open(b + 'body.html').read()
model = open(b + 'model.js').read()
ui = open(b + 'exp_logic.js').read() + '\n' + ''.join(open(b + 'ui/' + f).read() + '\n' for f in ['ui1.js', 'ui2.js', 'ui3.js', 'ui4.js'])
assert '</script' not in model and '</script' not in ui
out = head + body + '<script id="abm-model">\n' + model + '\n</script>\n<script>\n(function(){\n"use strict";\n' + ui + '})();\n</script>\n'
open(os.path.dirname(b.rstrip('/')) + '/abm.html', 'w').write(out)
print(len(out))
