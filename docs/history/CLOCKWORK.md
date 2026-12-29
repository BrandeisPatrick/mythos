# A five-minute check for a new tester

Use branch `bp/confident-ride-y6ram9` and a separate checkout of the game at `56faf8b046de75238973c65363395824de8a8a2a`. [The work index](WORK_INDEX.md) explains how to keep the documentation checkout while fetching that exact game. Start at [Controls](CONTROLS.md) for the wider test. This is a **staged** case on the real browser table. It checks an otherwise hard-to-deal hand without changing the game files or using a personal save. The other check through Home is described in [Devices](../plans/DEVICES.md).

## Run one case in both orientations

Use Node 22, the installed game dependencies, Playwright with its Chromium browser and Python 3. Set `MYTHOS_ROOT` to the full path of the game checkout, as in the work index. Run from the **documentation checkout root**. The first command extracts the complete little program below. The browser and HTTP server close after the test. Files are written in the ignored `build/` directory of the game copy. Move a prior report out of that folder first if you need to keep it.

```sh
set -e
: "${MYTHOS_ROOT:?Use the game checkout from the work index}"
mkdir -p "$MYTHOS_ROOT/build"
sed -n '/^```js$/,/^```$/p' docs/history/CLOCKWORK.md | sed '1d;$d' > "$MYTHOS_ROOT/build/check-clock.mjs"
test -s "$MYTHOS_ROOT/build/check-clock.mjs"
(cd "$MYTHOS_ROOT" && node build/check-clock.mjs)
```

Look for **two PASS lines** and no error. In each folder under `build/clockwork/` look at the four screenshots and `trace.json`. The gear is Tickit, id 700. The clock starts at seven. Tap Tickit. The 3D face should light ten, the real count should stay seven and Wind should appear. Cancel with Escape. The face and count return to seven. No card has moved. Tap again and touch **Wind**. Count and lights reach ten. Only 700 leaves the hand and it appears once in the grave. The test compares the rules fingerprint as well as these values. On a phone cancel with the × beside Wind. The first failed orientation stops the run. Preserve that trace before retrying.

**Observed under load.** A reviewer starting from the index confirmed both orientations on the unmodified program. An earlier run sharing all four processors caught ten lights 900 ms after cancel, with seven actual hours and the same hand. The following screenshot already showed seven lights. The idle rerun produced identical traces to a second successful run. Record a slow visible reset separately from a payment error. Keep the 900 ms checks intact.

If the first frame never appears, check the Chromium install, game checkout, local three.js and graphics support. If the 3D lights and count disagree after cancel, start with hand selection, `game/table.js`, `game/world.js` and the clock relic. If the fingerprint or card identity changes on preview, treat this as a rules or payment fault. Save the trace, viewport, commit and first wrong frame. **Stop after the evidence.** Never change the expected result to fit a failure. This check alone cannot clear a release or establish phone performance.

## Complete browser program

```js
import assert from 'node:assert/strict'
import { mkdir, writeFile } from 'node:fs/promises'
import { resolve, sep } from 'node:path'
import { serve, browser } from '../tools/sheet.mjs'

const server = await serve()
let b
try {
  b = await browser()
  for (const [width,height] of [[844,390],[390,844]]) {
    const name = width+'x'+height
    const dir = resolve('build/clockwork',name)
    await mkdir(dir,{recursive:true})
    const context = await b.newContext({ viewport:{width,height}, isMobile:true, hasTouch:true, deviceScaleFactor:2 })
    const p = await context.newPage()
    const trace = {name,errors:[]}
    try {
      p.on('pageerror', e => trace.errors.push(String(e)))
      const three = resolve('node_modules/three')
      await context.route('https://**/*', r => {
        const path = new URL(r.request().url()).pathname.match(/\/npm\/three@[^/]+\/(.+)$/)
        const f = path && resolve(three,path[1])
        return f?.startsWith(three+sep) ? r.fulfill({path:f,contentType:'text/javascript'}) : r.abort()
      })
      await p.addInitScript(() => {
        localStorage['mythos-gfx']='low'
        localStorage['mythos-upright']='1'
        localStorage['mythos-cam']='board'
      })
      await p.goto(server.url+'/index.html')
      await p.waitForFunction(() => !!window.game && !document.body.classList.contains('loading'))
      await p.evaluate(() => game.begin('Clockwork','Fish',5))
      await p.waitForFunction(() => !game.busy && game.d && document.querySelector('#hand button'))
      await p.evaluate(() => {
        const d=game.d
        d.turn=5
        d.player=0
        d.side[0].count=7
        d.side[0].field=Array(5).fill(null)
        d.side[0].hand=[{id:700,slug:'tickit',type:'monster'},{id:701,kind:'mend',type:'spell'},{id:702,kind:'equip',type:'spell'}]
        document.getElementById('meet').hidden=true
        game.draw()
      })
      const face = n => p.waitForFunction(n => !game.busy && game.world.mode==='board' && game.world.relics[0]?.lit===n,n)
      const state = async label => {
        const result = await p.evaluate(() => ({
          count: game.d.me.count, lit: game.world.relics[0].lit, fingerprint: game.d.check(),
          hand: game.d.me.hand.map(c => c.id), grave: game.d.me.grave.map(c => c.id),
          wind: !!document.querySelector('#acts [data-act="Wind"]')
        }))
        trace[label]=result
        await p.screenshot({path:dir+'/'+label+'.jpg',quality:90})
        return result
      }
      await face(7)
      const start = await state('1-before')
      assert.equal(start.count,7)
      const card = p.locator('#hand [data-id="700"]').first()
      await card.tap()
      await p.waitForTimeout(900)
      const preview=await state('2-preview')
      assert.deepEqual(preview,{...start,lit:10,wind:true})
      await p.keyboard.press('Escape')
      await p.waitForTimeout(900)
      assert.deepEqual(await state('3-cancel'),start)
      await card.tap()
      await p.waitForTimeout(900)
      await face(10)
      await p.locator('#acts [data-act="Wind"]').tap()
      await p.waitForFunction(() => !game.busy && game.d.me.count===10 && game.world.relics[0]?.lit===10)
      const paid=await state('4-wind')
      assert.notEqual(paid.fingerprint,start.fingerprint)
      assert.deepEqual(paid.hand,[701,702])
      assert.deepEqual(paid.grave,[...start.grave,700])
      assert.equal(paid.count,10)
      assert.equal(paid.lit,10)
      assert.deepEqual(trace.errors,[])
      console.log('PASS',name,'Clockwork 7 → preview 10 → cancel 7 → Wind 10. Only Tickit spent.')
    } catch (e) {
      trace.errors.push(String(e))
      await p.screenshot({path:dir+'/failure.jpg'}).catch(()=>{})
      throw e
    } finally {
      await writeFile(dir+'/trace.json',JSON.stringify(trace,null,2)+'\n')
      await context.close()
    }
  }
} finally {
  await b?.close()
  server.close()
}
```
