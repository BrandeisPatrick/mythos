#!/bin/bash
# Brings the painted textures the exported lands use: pictures.sh tex_dir name...   (surfaces as jpg in tex/, pictures with holes as png in art/)
cd "$(dirname "$0")/../Assets/StreamingAssets"; T="$1"; shift
for n in "$@"; do
  if [[ $n == r_water* || $n == r_stream* ]]; then sips -Z 768 "$T/$n.png" --out "art/$n.png" >/dev/null     # lines of light on water
  elif [ -f "$T/${n}_rh.png" ]; then sips -s format jpeg -s formatOptions 82 -Z 1024 "$T/$n.png" --out "tex/$n.jpg" >/dev/null; sips -s format jpeg -s formatOptions 82 -Z 512 "$T/${n}_rh.png" --out "tex/${n}_rh.jpg" >/dev/null
  elif [[ $n == *sky* && $n != sg_* ]]; then sips -s format jpeg -s formatOptions 88 -Z 2048 "$T/$n.png" --out "art/$n.jpg" >/dev/null
  elif [ -f "$T/$n.png" ]; then sips -Z 768 "$T/$n.png" --out "art/$n.png" >/dev/null; else echo "no picture $n"; fi
done
