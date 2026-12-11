#!/bin/bash
# Build the optional cockpit as a single self-hosted script for the post and preview frame.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
npm install --prefix "$work" --cache "$work/npm-cache" --no-package-lock --no-save --no-audit --no-fund --ignore-scripts three@0.187.0 esbuild@0.25.12
NODE_PATH="$work/node_modules" "$work/node_modules/.bin/esbuild" "$root/_scripts/driving-view.js" \
  --bundle --minify --format=iife --target=es2020 --supported:template-literal=false --legal-comments=none \
  --banner:js="/*! $(cat "$work/node_modules/three/LICENSE") */" \
  --outfile="$root/assets/lessons/driving-cockpit.min.js"
python3 - "$root" <<'PY'
from pathlib import Path
import hashlib, re, sys
root = Path(sys.argv[1])
asset = root / "assets/lessons/driving-cockpit.min.js"
template = root / "assets/lessons/what-is-an-agent.template.txt"
version = hashlib.sha256(asset.read_bytes()).hexdigest()[:12]
source, n = re.subn(r"(driving-cockpit\.min\.js\?v=)[a-z0-9]+", lambda match: match[1] + version, template.read_text())
if n != 1:
    raise ValueError("The lesson must reference the cockpit bundle once")
template.write_text(source)
PY
