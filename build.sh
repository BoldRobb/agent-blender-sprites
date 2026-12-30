#!/usr/bin/env bash
# Everything from script to sprite: ./build.sh [name…]   BLENDER and PYTHON may name the programs.
set -e
cd "$(dirname "$0")"
tools=skills/blender-sprites/scripts
large=" dragon bone_king colossus horseman broodmother duelist "
places=" cathedral grotto ramparts foundry "
for name in ${@:-lamplighter fox bellfish $large $places}; do
  script=examples/$name.py
  [[ $places == *" $name "* ]] && script=examples/places/$name.py
  "${BLENDER:-blender}" -b --python-exit-code 1 -P $script -- build/$name > build-$name.log 2>&1 || { tail -30 build-$name.log; exit 1; }
  rm build-$name.log
  "${PYTHON:-python}" $tools/pixels.py build/$name examples/sprites/$name --godot res://sprites/$name
  if [[ $large == *" $name "* ]]; then "${PYTHON:-python}" $tools/preview.py examples/sprites/$name $name media/$name.webp --in-turn
  elif [[ $places != *" $name "* ]]; then "${PYTHON:-python}" $tools/preview.py examples/sprites/$name $name media/$name.webp; fi
done
