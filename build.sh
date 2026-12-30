#!/usr/bin/env bash
# Everything from script to sprite: ./build.sh [example…]   BLENDER may name the program.
set -e
cd "$(dirname "$0")"
tools=skills/scripted-sprites/scripts
for name in "${@:-lamplighter fox bellfish}"; do for one in $name; do
  "${BLENDER:-blender}" -b --python-exit-code 1 -P examples/$one.py -- build/$one > build-$one.log 2>&1 || { tail -30 build-$one.log; exit 1; }
  rm build-$one.log
  "${PYTHON:-python}" $tools/pixels.py build/$one examples/sprites/$one --godot res://sprites/$one
  "${PYTHON:-python}" $tools/preview.py examples/sprites/$one $one media/$one.webp
done; done
