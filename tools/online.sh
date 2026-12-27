# is what the link serves the same as what was released? tools/online.sh <tested commit>
# Compares with the gh-pages branch itself (not build/site, which may still be the old build), and first makes sure that branch holds the tested commit.
cd "$(dirname "$0")/.."; T=$1; [ -n "$T" ] || { echo "usage: tools/online.sh <tested commit>"; exit 2; }
h(){ sha256sum | cut -c1-16; }
git fetch -q --depth=2 origin refs/heads/gh-pages:refs/remotes/origin/gh-pages || exit 1
P=$(git rev-parse refs/remotes/origin/gh-pages)
F="$(git diff --name-only --diff-filter=AM $P~1 $P | grep -E '\.(glb|webp|js|json|css|html)$' | shuf -n 12 --random-source=<(yes)) assets/monsters/index.json index.html"
n=0; for f in $(git diff --name-only --diff-filter=AM $P~1 $P | grep '_web.glb$' | head -8); do [ "$(git show $P:$f | h)" = "$(git show $T:$f | h)" ] && n=$((n+1)) || { echo "gh-pages does not hold $T yet: $f"; exit 1; }; done
# the code itself must be the tested one too: a release without new models would otherwise prove nothing
for f in game/table.js game/world.js game/rules.js game/table.css game/quiet.css game/why.js index.html game/skin.css viewer/icons.css viewer/print.js; do [ "$(git show $P:$f 2>/dev/null | h)" = "$(git show $T:$f | h)" ] || { echo "NOT RELEASED: gh-pages does not hold $T ($f differs)"; exit 1; }; done
F="$F game/table.js game/world.js game/rules.js game/table.css game/quiet.css game/why.js"
for i in $(seq 1 7); do bad=
  for f in $F; do [ "$(curl -s -m 20 "https://brandeispatrick.github.io/mythos/$f?x=$RANDOM" | h)" = "$(git show $P:$f | h)" ] || { bad=$f; break; }; done
  [ -z "$bad" ] && { echo "LIVE = $T (gh-pages ${P:0:7}, $n models equal the tested ones, $(echo $F | wc -w) files compared) $(date -u +%H:%M)"; exit 0; }
  sleep 10
done
echo "NOT YET LIVE: $bad differs, $(date -u +%H:%M:%S)"; exit 1
