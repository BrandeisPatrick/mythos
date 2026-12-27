# A gated model task from start to stop

Branch `bp/confident-ride-y6ram9`. Game `56faf8b046de75238973c65363395824de8a8a2a`. Read [the work index](README.md), [the roster](../monsters/REVIEW.md) and [the wider spacing results](../monsters/FIT.md). Plant is `Garden` in code. Sylvagrand is its **C ace**. Keep it large and detailed. Separate the petals around the face without losing the rose or making the back look thin. Keep today available throughout.

**Status.** The current rig is in play. The two still alternatives are evidence for a choice. Neither has clearance in every slot. There is no owner pick yet. Reviewing or replaying the measurements is safe now. Do not rig a study, alter the live geometry, resize the family or draw a production card.

## Identify exactly what was shown

1. In the private review open Shapes, Plant, Sylvagrand. The saved equivalent is `Mythos-studies-3.html`. Enlarge each picture and inspect front, rear, table and In row for both seats. Use Rotate 3D in the hosted review or `Mythos-3D-viewer.html` offline. Ask **Which shape should Sylvagrand keep?** Keep today, Draft 1, Draft 2 or skip. Keep a written answer for this revision in the private work record.
2. Use `Mythos-fit-kit.zip` for the broad scan and `Mythos-3D-studies-3.zip` for the authoring sources and earlier images. Unpack them in different directories. Models live under `lab/work/models/stills/` in the fit kit and `work/models/stills/` in the study archive. Compare the first 16 digits of each SHA-256 before inspecting a model.
3. Today's reference is `assets/monsters/sylvagrand/sylvagrand_web.glb` in the checkout. The source is `blender/monsters/sylvagrand.py`. Do not mistake the similarly named card WebP for a mesh.

| Shape | Fit kit file | Digest prefix | New deckmate contacts | Clipped upright views |
|---|---|---|---:|---:|
| Draft 1, Rose mantle | `sylvagrand-a.glb` | `cbf12703707a7d1e` | 7 | 5 |
| Draft 2, Climbing rose | `sylvagrand-b.glb` | `1e93881520678bb3` | 7 | 6 |

## Audit both seats now

Set `MYTHOS_ROOT` to the prepared game checkout from the work index. Run this inside the extracted **fit kit**. The verifier checks the actual mesh inputs and report hashes. The Python program below reads the saved 3D measurements, so no rig or graphics card is required.

```sh
node ops/slot-coverage/replay.mjs --verify
python3 - <<'PY'
import csv, pathlib, hashlib
base = pathlib.Path('ops/slot-coverage/out')
def rows(name, key):
    with (base / name).open(newline='') as f:
        return [r for r in csv.DictReader(f) if r[key] == 'sylvagrand']
for pick, prefix in [('a','cbf12703707a7d1e'), ('b','1e93881520678bb3')]:
    mesh = pathlib.Path('lab/work/models/stills/sylvagrand-'+pick+'.glb')
    assert hashlib.sha256(mesh.read_bytes()).hexdigest().startswith(prefix)
hits = rows('contacts.csv', 'subject')
clips = rows('clipped.csv', 'slug')
for pick, expected in [('today',[21,26,14,12,0,5]),('a',[13,22,8,14,7,5]),('b',[13,21,14,18,7,6])]:
    cases = [r for r in hits if r['choice'] == pick]
    values = [sum(r['test'] == group and r['seat'] == seat for r in cases)
              for group in ('other','copy') for seat in ('0','1')]
    values.append(sum(r['test']=='other' and r['classification']=='new' for r in cases))
    values.append(sum(r['choice']==pick and r['viewport']=='390x844' for r in clips))
    print(pick,values)
    assert values == expected
print('Recorded results agree. Both drafts still need clearance.')
PY
```

The six numbers are near and far contacts with teammates, near and far contacts with a duplicate, **new** teammate contacts and upright clipping. They count specific stress cases. The views above are the earlier middle slot and can look clear even where these other cases fail. To recompute every subject run `node ops/slot-coverage/replay.mjs --full`. The quick `--sample` checks Skyhook only. Keep the original reports as controls.

## After an explicit shape pick

- **Today or skip.** Preserve the existing character. Keep its known contacts documented. Skip carries no permission for a replacement.
- **Draft 1 or 2.** Record the exact draft, file, hash and any owner comments. In a private scratch copy reproduce idling at 0.65 seconds. Start with Amanitor on the left of the near attacker in slots 0 and 1. Use `contacts.csv` to find the far cases, swapping attack and defence. Check all five neighbours, duplicate and the other proposed Plant draft together. Compare the same pose with today's character. Separate actual triangle intersections from the camera hiding the face.
- **Repair first.** Investigate folded side petals, neck clearance and upright camera framing. Nobody has found a passing size and angle for these two shapes. Preserve the picked silhouette. If a repair changes that silhouette, show it for a new choice. Recreate the measurements for edited files in a new run, keeping the immutable kit and the game separate. For each version expect 320 teammate and 64 duplicate cases across both seats. Require no new contacts, inspect each remaining case, and resolve visible clipping.
- **Rig only after selection and fitting.** Follow [the builder's checks](MONSTERS.md). Keep the attachment points, hover, pose and identity of the attack. Compare entrance, guard, attack, impact and recovery from both seats against small and large opponents. The [attack work](ATTACKS.md) shares this model, so schedule one final geometry owner. Inspect the real Home → Plant → duel → call → save → resume path on a landscape phone and upright. Keep the separate card-art decision intact. Stop before release until the approved files and the whole chain are verified.
