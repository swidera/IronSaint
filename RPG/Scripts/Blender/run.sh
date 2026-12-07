#!/bin/sh
# usage: run.sh face|all [tag]
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$B" -b --factory-startup --python "C:/Users/alext/IronSaint/RPG/Scripts/Blender/teren_build.py" -- "$@" 2>&1 | grep -v -E "^\[INFO|^Fra:|Rendering [0-9]+ / " 
