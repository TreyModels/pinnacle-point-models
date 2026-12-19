"""Run the archive's unittest and standalone assertion tests in isolated processes."""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
HARNESS = '''import inspect, importlib.util, pathlib, sys, unittest
path = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(path.parent))
spec = importlib.util.spec_from_file_location('archive_test', path)
module = importlib.util.module_from_spec(spec); sys.modules[spec.name] = module
spec.loader.exec_module(module)
functions = [(name, fn) for name, fn in inspect.getmembers(module, inspect.isfunction) if name.startswith('test_')]
for name, fn in functions:
    fn(); print('ok', name, flush=True)
suite = unittest.defaultTestLoader.loadTestsFromModule(module)
result = unittest.TextTestRunner(verbosity=2).run(suite)
print('TOTAL', len(functions) + result.testsRun)
if not result.wasSuccessful(): raise SystemExit(1)
'''


def main(out):
    paths = sorted(ROOT.glob('models/*/test*.py')) + sorted(ROOT.glob('tests/test*.py'))
    with out.open('w') as f:
        for path in paths:
            start = time.monotonic()
            cwd = path.parent if path.parent.name != 'tests' else ROOT
            result = subprocess.run([sys.executable, '-c', HARNESS, str(path)], cwd=cwd, capture_output=True, text=True)
            line = dict(path=str(path.relative_to(ROOT)), returncode=result.returncode,
                        seconds=time.monotonic()-start, stdout=result.stdout, stderr=result.stderr)
            f.write(json.dumps(line)+'\n'); f.flush()
            print(path.relative_to(ROOT), result.returncode, f'{line["seconds"]:.1f}s', flush=True)


if __name__ == '__main__': main(Path(sys.argv[1]))
