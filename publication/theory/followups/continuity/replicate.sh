#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -R inputs main grid controls engines stress lineages run.sh verify.py "$work/"
(cd "$work" && find main grid controls engines stress lineages -name '*.csv' -delete && bash run.sh)
python3 "$work/verify.py" "$PWD"
