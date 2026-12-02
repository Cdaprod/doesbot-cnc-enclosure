#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python generator/generate.py --mechanical
for p in generator/presets/*.yaml; do
 python generator/generate.py --config "$p" --output "exports/$(basename "$p" .yaml).stl"
done
python scripts/test.py
python scripts/export_3mf.py
if [ "${RENDER:-1}" = 1 ]; then
 "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --python scripts/render.py
fi
python scripts/package.py
