set -e
/opt/paint-venv/bin/pip install -q -U "openvino>=2026.5.0" "openvino-genai>=2026.5.0.0" "openvino-tokenizers>=2026.5.0.0" numpy pillow
R=OpenVINO/FLUX.2-klein-4B-int4-ov; cd "$(dirname "$0")/klein"
for f in $(curl -s "https://huggingface.co/api/models/$R" | python3 -c "import json,sys; [print(s['rfilename']) for s in json.load(sys.stdin)['siblings']]" | grep -vE "^\.git|README|\.(png|jpg)$"); do mkdir -p "$(dirname "$f")"; [ -s "$f" ] || curl -sSfL --retry 4 -o "$f" "https://huggingface.co/$R/resolve/main/$f"; done; echo READY; du -sh .
