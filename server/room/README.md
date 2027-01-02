# The meeting place for two players

A tiny relay: one player opens a room and gets five letters, the other types them, and from then on the relay passes their words on. It knows nothing of the
game, stores nothing, has no accounts and writes no log. Each device plays the whole duel itself.

- `hall.js`: the rooms and their limits. Both servers below share it.
- `worker.js`, `wrangler.toml`: for Cloudflare. Nothing has been put online yet.
- `local.mjs`: the same on this computer, without any packages.
- `room.test.mjs`: the tests, `node --test server/room/room.test.mjs`.

## Try it on this Mac

    node server/room/local.mjs --port 8787

    # two players, in two more terminals
    P="unity/builds/Prototype/Mac/Mythos Prototype.app/Contents/MacOS/Mythos Prototype"
    "$P" -relay ws://127.0.0.1:8787/room -friend host -deck Dragon      # the log shows the code: FRIEND LINE Waiting ACDEF
    "$P" -relay ws://127.0.0.1:8787/room -friend ACDEF -deck Garden

`-auto` lets the computer play for a side. `bash unity/Prototype/tools/friends.sh OUT "-auto" "-auto"` starts everything at once and compares the two sides.
Without Unity: `bash unity/rules-check/line.sh` plays whole duels over the local relay, with broken lines and a minute of silence.

## Switch it on, once

It needs a Cloudflare account. These commands put it online, so they are for the owner alone:

    cd server/room
    npx wrangler login          # opens the browser
    npx wrangler deploy         # prints the address, like https://mythos-room.NAME.workers.dev
    curl -i https://mythos-room.NAME.workers.dev/room      # any answer that is not an error page of Cloudflare: it runs

Then put that address, with `wss://` in front and `/room` behind, into the one constant `Address` at the top of `unity/Prototype/Assets/Runtime/Online.cs`:

    const string Address = "wss://mythos-room.NAME.workers.dev/room";

and build the players again. To switch it off: `npx wrangler delete`, and empty the constant.

## What it costs

From memory, not looked up: check Cloudflare's price page before you rely on it. The free plan allows about 100,000 requests and 13,000 GB-seconds of Durable
Objects a day. All rooms live in one object, which can use at most 10,800 GB-seconds a day even if it never sleeps. Twenty incoming messages count as one
request, so a duel needs about 30 requests: some 3,000 duels a day cost nothing. Above that the paid plan starts at 5 dollars a month.

## Limits

Two players in a room, 2,000 characters a message, 80 messages in ten seconds, 16 lines and ten wrong codes in ten minutes from one address. A room closes after ten
minutes without a word between the two, or after two and a half when both are away. Whoever is away for more than a minute in the middle of a duel loses it.
