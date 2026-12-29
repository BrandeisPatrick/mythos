# Fetches the picture model (4.4 GB, free licence Apache 2.0) into ./model and what runs it into ./venv: bash get_model.sh
set -e; cd "$(dirname "$0")"; [ -d venv ] || python3 -m venv venv
venv/bin/pip install -q "openvino>=2026.5.0" "openvino-genai>=2026.5.0.0" "openvino-tokenizers>=2026.5.0.0" numpy pillow
R=OpenVINO/FLUX.2-klein-4B-int4-ov; mkdir -p model; cd model
for f in $(curl -s "https://huggingface.co/api/models/$R" | python3 -c "import json,sys; [print(s['rfilename']) for s in json.load(sys.stdin)['siblings']]" | grep -vE "^\.git|README|\.(png|jpg)$"); do mkdir -p "$(dirname "$f")"; [ -s "$f" ] || curl -sSfL --retry 4 -o "$f" "https://huggingface.co/$R/resolve/main/$f"; done; echo READY; du -sh .
