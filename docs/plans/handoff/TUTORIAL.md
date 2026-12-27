# A first duel without a lecture

**The lesson is planned. It is absent from the playable game.** Branch `bp/confident-ride-y6ram9` at `56faf8b046de75238973c65363395824de8a8a2a`. Follow [the handover](../../../HANDOFF.md). Build after [the fights](ATTACKS.md) and before new monsters. The [duel controls](CONTROLS.md) and calling rules are live. Coordinate the Home and deck entry points with the screens implementer.

The aim from [the original plan](../tutorial/PLAN.md) is still useful. In three turns of their own a new player summons, strikes, takes a hit, sets a trap and cooks a winning dish. Use the real table, a prepared deal and an unusually gentle rival. A player may ignore every suggestion, leave or continue. Keep [Style](../../STYLE.md), [Lessons](../../LESSONS.md) and [Play](../../PLAY.md) beside the implementation.

## What works in the draft today

A read-only Node replay used [the draft](../tutorial/game_lesson.js), the [current Duel class](../../../game/rules.js) and the same card data as `game/table.js`. Both routes below won on game turn 6, the player's third turn, with interactive choices enabled. This checks allowed moves and life totals. It does not check the browser, timers, hint quality, save files, every route or a real beginner.

| Point | Old walkthrough | Checked at this revision |
|---|---|---|
| Start | 2,800 each | 3,000 each. Aged Cheddar 1,700 twice, Golden Bun 900, Cook. Only Cheeseburger waits in this lesson. A normal duel starts at 8,000. |
| First attack | 1,600 direct | Cheddar hits for 1,700. The rival has 1,300 left. |
| First reply | Pipraptor 1,900 beats 1,600 | Pipraptor 1,800 beats 1,700. Lose 100 and draw Vengeful Mirror. Life is 2,900. |
| Second reply | Domelet joins Pipraptor | Set Mirror, summon Cheddar, finish. Tricerion arrives. Pipraptor attacks. **Use** removes it and Flame Patty 1,900 arrives in hand. **Pass** loses Cheddar and another 100, then draws Order Up! Play it to recover the missing ingredients. |
| Last attack | Cheeseburger 3,100 against Domelet 1,900 | Cook Cheddar, Bun and Patty. Cheeseburger 3,200 beats Tricerion 1,900 by 1,300. The rival reaches exactly zero. The player has 2,900 after Use or 2,800 after Pass. |

Compute both starting lives from the first hit plus the final difference. The old example was `1600 + (3100 − 1900) = 2800`. Today it is `1700 + (3200 − 1900) = 3000`. Use `cast` to select eligible Dinosaurs by their actual values and `deal` to compute life. Do not hard-code the table above in production. Cheeseburger is the lesson dish. Clubossus at 3,500 is Kitchen’s great monster for the later deck exercise.

### Reproduce both routes

Run from the project root with Node 22. This is a snapshot check against the stated revision. If it breaks after balance work, recompute the encounter and check that the lesson still teaches the same decisions.

```sh
node --input-type=module <<'JS'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import * as R from './game/rules.js'
import * as L from './docs/plans/tutorial/game_lesson.js'
const cards = JSON.parse(readFileSync('assets/monsters/index.json', 'utf8'))
  .filter(c => c.web).map(R.knit)
for (const pass of [false, true]) {
  const d = L.deal(R, cards)
  d.choice = true
  const hand = k => d.side[0].hand.find(c => (c.slug ?? c.kind) === k).id
  const zone = (k, p = 0) => d.side[p].field.findIndex(m => m?.slug === k)
  const life = () => d.side.map(s => s.life)
  function move(a) {
    d.do(a)
    let limit = 10
    while (d.winner === null && d.player === 1 && !d.ask) {
      assert(--limit > 0)
      const m = L.rival(d)
      if (!m) L.lay(d)
      d.do(m ?? {a:'finish'})
    }
  }
  assert.deepEqual(life(), [3000, 3000])
  move({a:'summon', id:hand('cheddar')})
  move({a:'attack', z:zone('cheddar'), t:null})
  move({a:'finish'})
  assert.deepEqual(life(), [2900, 1300])
  move({a:'set', id:hand('mirror')})
  move({a:'summon', id:hand('cheddar')})
  move({a:'finish'})
  assert.equal(d.ask.when, 'attack')
  move({a:'answer', z:pass ? null : d.ask.may[0]})
  if (pass) move({a:'play', id:hand('sign')})
  move({a:'play', id:hand('make'), as:d.side[0].extra[0].id})
  move({a:'attack', z:zone('cheeseburger'), t:zone('tricerion', 1)})
  assert.equal(d.winner, 0)
  assert.deepEqual(life(), [pass ? 2800 : 2900, 0])
  console.log(pass ? 'Pass' : 'Use', d.turn, life())
}
JS
```

The historical [test script](../tutorial/lesson.mjs) defaults to an old sibling checkout and imports [stand-ins](../tutorial/standin.mjs). `node docs/plans/tutorial/lesson.mjs .` points it at this checkout for diagnosis only. The old report of 230 checks, 5,705 positions and 5,000 random players predates current rules. Only Kitchen, Dragon, Hero and Topology used real rules for the old deck exercises. The other 19 used substitutes. The plan also records alternative numbers that allowed wins without cooking. Recheck this property explicitly. No current exhaustive pass is established.

## Implementation in order

1. **Rules implementer** creates two new files, `game/lesson.js` and `game/lesson.test.js`, for the small encounter and its checks. Keep these independent of the browser. Use `.filter(c => c.web).map(knit)`, `Duel.do` and current recipes. Keep the custom hand, Dino selection, one attack per rival turn, 500 life safety floor and draw ordering local to the lesson. Call `lay` only before the scripted rival finishes. Set the same choice handling as the table. Keep the normal AI, card data and game rules untouched.
2. **One table integrator** owns `game/table.js`, with the screens implementer handling agreed changes in `game/lobby.js` and `index.html`. Connect the existing `lobby.lessons` hooks. `first()` returns `{start, skip}` when eligible, `of(deck)` returns a handler only for a verified exercise, and `open()` leads from How to play. The buttons `#play`, `#with`, `#pass` and `#try` are already wired. The first two share a handler. Avoid installing a competing click listener.
3. Start with a fresh Home visit on Kitchen. **Duel** starts the lesson and **Skip** opts out. A deliberate deck change must start the requested ordinary duel, even if the player later returns to Kitchen. Track first-visit eligibility before `lobby.take` writes `mythos-deck`. Distinguish initial selection from a deliberate change. Preserve the existing order for friend reconnects, invitations, Continue and saved duels. A lesson must never intercept those. Keep replay available in How to play.
4. Share `begin` and `open` setup for the arena and table. Use the scripted decision only inside the solo lesson branch of `rival`. Process events in `act`, `replies` and `rival`, including the trap question. Keep the immediate save before waiting for animation. At victory offer **Choose a deck** and **Next rival**. Keep the ladder, ordinary win tracking, friend protocol and Island state untouched.
5. **Persistence implementer** supplies isolated save helpers for the integrator. Use a new versioned key such as `mythos-lesson-1`. Keep `mythos-duel-7` and `mythos-left` intact in both storage areas. Guard `save`, `forget`, `restore` and `score` before any normal side effect. Check lesson schema, seed, rolls, card IDs, log, pending `ask` and `chain`, and the saved turn start. Examine `renew` before reuse because it can add a missing spell or redistribute extra cards. A damaged practice save must leave the real duel recoverable.
6. Snapshot with `mark` **only at the start of the player's turn**. The old runner also marks after ordinary player actions. On a losing move restore the turn start once with `again`, redraw without replaying entrances and say “Once more from here.” Cancel stale callbacks on Back, reload, restart or leaving the lesson.
7. **Interaction implementer** supplies the hint logic and rendering through the table integrator. Use one quiet white edge, ring or button at a time. Keep the existing violet recipe state separate. Reset after input. Wait 0.6 seconds for the first action, 6 seconds for a new one and 12 seconds for a familiar one. Pause for open cards, menus, questions, movement and the rival’s turn. Never suggest self-damage, reveal hidden information, lock a legal move or animate an arrow. Let End turn speak for itself.
8. Show “At 0 you win.” once at the rival’s life. For the first opposed blow show `1800 − 1700` becoming `−100`, then send **one** number to life. Use actual battle events and the existing number path. A shield shows zero when no life was lost. Keep the recipe preview reversible. Only the named Cook action spends pieces. Test new players before extending optional 10-second hints to their first three solo duels. Never run hints against a friend.

## Deck exercises come second

The draft `stage` expects `call.card`, `whole`, `since` and `slow`. Today all four `CALL` entries use `who`, `from` and `run`. Only stack and sum set `free: true`. The draft’s `{a:'call', id}` is stale. A free call uses `{a:'call', as:aceId}`. A calling spell uses `{a:'play', id:spellId, as:aceId}`. Match `game/table.js` for explicit `tributes` and `ids` and use `d.recipe` and `d.calls` to verify the price.

Build exercises from actual eligible cards. Include Clockwork’s count, Bird’s delayed return, the graveyard, forms, tokens and responses where relevant. The old search fixes random draws, merges partial states and silently discards thrown moves. Include every legal action and the state that can change its result, report rejected generated moves and replay the winning line against a fresh Duel. Expose Try only for exercises verified this way. Keep the expensive search off a phone.

## Checks to add and run

- **Fast** — port the two paths above and all 18 wrong turns. Check no early or unintended win, no infinite retry, and recovery by the seventh own turn under the plan’s conditions. Test Pass, Use, an empty field, declining Cook, taking a losing fight, a full hand and repeated End turn. Compare the state before and after asking for a hint.
- **Continuity** — reload before and after every input including an open question, an animation and a retry. Leave through Home and browser Back. Resume a separate real duel and verify the same save, ladder and invitation handling. Test unavailable storage.
- **Long** — enumerate reachable states through three own turns, run 5,000 seeded random players and the worst case, test hint safety in 120 real solo duels, and prove each of 23 exercises has an ace win within four moves, no bypass and no forced loss. Report counterexamples with seed and move list. Add the long checks to the chain without replacing existing coverage.
- **Browser reviewer** — add a dedicated first-visit browser test. Existing touch and page tests cover regressions. Preserve their ordinary duel paths explicitly through Skip or a chosen deck. Test touch and mouse in both orientations, keyboard, reduced motion and a small landscape phone. Run one heavy job at a time without paid resources.

```sh
npm test
node tools/pages.mjs w=844 h=390
node tools/touch.mjs w=390 h=844
node tools/resume.mjs 1280 720 1
node tools/pair.mjs
MYTHOS_JOBS=1 bash tools/chain.sh
```

Serve with `python3 -m http.server 8120 --bind 127.0.0.1`. Visit the root without a test query in fresh profiles at 844 × 390 and 390 × 844. Tap **Duel** without calling any internal setup helper. Play both routes from Home, then Skip, another deck, Continue and a friend link in separate runs. Record time to first hit, total time, actual taps and pauses over ten seconds. The first-hit target is under 30 seconds. The plan’s 13 and 67 seconds are estimates.

**Owner and newcomer review.** Provide a private playable candidate and a short phone recording. Ask the owner one question, **Should this be the first duel?** Offer **Yes** or **Revise**, with a copyable reply. Let the owner’s beginner play without coaching, then repeat with other first-time players. Log where they stop or misread the next action and which device they used. No real beginner or physical phone result is established yet. Update Play, the original plan, Open, handover, Style and Lessons with observed results. Follow [shared release checks](README.md) before any permitted release.
