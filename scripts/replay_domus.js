// Replay archived rev8 regression with paths resolved to the preserved rev7 and rev8 source.
const fs = require('fs');
const path = require('path');
const {createRequire} = require('module');
const root = path.resolve(__dirname, '..', 'earlier');
for (const variant of ['domus-rev8','domus-rev8b','domus-rev9']) {
    const base = path.join(root, variant, 'rev8');
    const file = path.join(base, 'rev8regress.js');
    const code = fs.readFileSync(file, 'utf8').replace("./server/rev7/src/model.js", path.join(root,'domus-rev7','src','model.js')).replace('process.exit(ok?0:1)', 'if (!ok) process.exitCode=1');
    console.log('Variant:', variant);
    new Function('require','__dirname',code)(createRequire(file),base);
}
