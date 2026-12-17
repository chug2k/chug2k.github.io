#!/bin/bash
# Rebuild the self-hosted PDF.js display layer and worker when upgrading PDF.js.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$work"
npm install --cache "$work/npm-cache" --no-save --no-audit --no-fund --ignore-scripts pdfjs-dist@6.5.438 esbuild@0.25.12
out="$root/assets/pdfjs"
mkdir -p "$out"
dist=node_modules/pdfjs-dist
cp "$dist/LICENSE" "$out/LICENSE.txt"
cp "$dist/legacy/build/pdf.worker.min.mjs" "$out/"
cp -R "$dist/standard_fonts" "$out/"
sed 's/[[:blank:]]*$//' "$dist/standard_fonts/LICENSE_LIBERATION" > "$out/standard_fonts/LICENSE_LIBERATION"
cat > viewer.mjs <<'EOF'
export { AnnotationEditorType, AnnotationMode, getDocument, GlobalWorkerOptions } from "pdfjs-dist/legacy/build/pdf.mjs";
export { EventBus, LinkTarget, PDFLinkService, PDFViewer } from "pdfjs-dist/legacy/web/pdf_viewer.mjs";
EOF
node_modules/.bin/esbuild viewer.mjs --bundle --format=esm --minify --target=es2022 \
  --banner:js='/*! PDF.js 6.5.438 · Mozilla Foundation · Apache 2.0 · see LICENSE.txt */' \
  --outfile="$out/viewer.mjs"
node_modules/.bin/esbuild "$dist/legacy/web/pdf_viewer.css" --minify --bundle \
  --loader:.svg=dataurl --loader:.gif=dataurl --outfile="$out/viewer.css"
