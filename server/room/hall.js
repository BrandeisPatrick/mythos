// The rooms in which two players meet. This file knows nothing of sockets or of Cloudflare: worker.js and local.mjs give it lines, it gives back texts.
// Nothing is stored and nobody has an account. A room lives in memory: its code, and for each of its two seats a random key that the player's game made up.
// What the two games say to each other is passed on unread (everything that begins with ">").
//
//   the game says                              the hall answers
//   {"k":"host","key":K}                       {"k":"in","code":"ACDEF","seat":0,"here":false}    a new room
//   {"k":"host","key":K,"code":"ACDEF"}        the same room again after a break; made anew if the hall has forgotten it
//   {"k":"join","key":K,"code":"ACDEF"}        {"k":"in","code":"ACDEF","seat":1,"here":true}
//   ?                                          !                     the heartbeat, every few seconds
//   >text                                      >text to the other one
//   {"k":"leave","why":"left"}                 the other one hears {"k":"left","why":"left"}
//   {"k":"out"}                                only the host: whoever sits there is no player of this game
//   and by itself: {"k":"here"} the other one is there, {"k":"gone"} their line is broken, {"k":"no","why":W} and the line is closed.
//   W: unknown, full, taken, slow (too many wrong codes), busy (no more rooms), quiet (ten silent minutes), odd, or the word with which the other one left.

export const LETTERS = 'ACDEFGHJKMNPQRTUWXY34679'; // nothing that looks like something else
export const LIMITS = {
  text: 2000,         // characters in one message
  burst: 80,          // messages from one line in ten seconds
  hello: 10_000,      // so long a line may say nothing before it is in a room (milliseconds, as all times here)
  dead: 12_000,       // so long a line may be silent, without even a heartbeat
  silent: 600_000,    // so long a room may go without a word between the two
  empty: 150_000,     // so long a room of two waits when both are away: the games give up after a minute
  rooms: 4000,
  lines: 16,          // open lines from one address
  wrong: 10,          // wrong codes from one address ...
  forget: 600_000,    // ... within this time
};
const isKey = (v) => typeof v === 'string' && /^[0-9a-f]{32}$/.test(v);
export const isCode = (v) => typeof v === 'string' && v.length === 5 && [...v].every((c) => LETTERS.includes(c));

export class Hall {
  rooms = new Map();  // code: { code, seats: [{ key, line }, { key, line } or null], at, over, word }
  lines = new Set();
  wrong = new Map();  // address: { n, until }
  constructor({ now = Date.now, limits = {}, random = (n) => crypto.getRandomValues(new Uint8Array(n)) } = {}) { this.now = now; this.max = { ...LIMITS, ...limits }; this.random = random; }

  /** A new line. way: { send(text), close() }. address: where it comes from, kept only in memory and only to count. Returns what the transport has to call. */
  enter(way, address = '') {
    const line = { way, address: net(address), room: null, seat: -1, heard: this.now(), since: this.now(), burst: 0, tick: this.now(), shut: false };
    this.lines.add(line);
    if ([...this.lines].filter((l) => l.address === line.address).length > this.max.lines) this.no(line, 'busy');
    return { hear: (text) => this.hear(line, text), gone: () => this.gone(line) };
  }

  hear(line, text) {
    if (line.shut) return;
    const now = this.now();
    line.heard = now;
    if (now - line.tick > 10_000) { line.tick = now; line.burst = 0; }
    if (typeof text !== 'string' || text.length > this.max.text || ++line.burst > this.max.burst) return this.no(line, 'odd');
    if (text === '?') return this.say(line, '!');
    if (text[0] === '>') {
      if (!line.room || line.room.over) return;
      line.room.at = now;
      const other = line.room.seats[1 - line.seat]?.line;
      if (other) this.say(other, text);
      return;
    }
    let m; try { m = JSON.parse(text); } catch { return this.no(line, 'odd'); }
    if (!m || typeof m !== 'object') return this.no(line, 'odd');
    if (m.k === 'host' && !line.room) return this.host(line, m);
    if (m.k === 'join' && !line.room) return this.join(line, m);
    if (m.k === 'leave') return line.room ? this.leave(line, m.why) : this.shut(line);
    if (m.k === 'out' && line.room && line.seat === 0) { const guest = line.room.seats[1]; line.room.seats[1] = null; if (guest?.line) this.no(guest.line, 'odd'); return; }
    this.no(line, 'odd');
  }

  host(line, { key, code }) {
    if (!isKey(key) || (code !== undefined && !isCode(code))) return this.no(line, 'odd');
    let room = code && this.rooms.get(code);
    if (room && room.seats[0].key !== key) return this.no(line, 'taken');
    if (!room) {
      if (this.rooms.size >= this.max.rooms) return this.no(line, 'busy');
      while (!code || this.rooms.has(code)) code = this.code();
      room = { code, seats: [{ key, line: null }, null], at: this.now(), over: null, word: null };
      this.rooms.set(code, room);
    }
    this.sit(line, room, 0);
  }

  join(line, { key, code }) {
    const count = this.wrong.get(line.address);
    if (count && count.until > this.now() && count.n >= this.max.wrong) return this.no(line, 'slow');
    const room = isCode(code) ? this.rooms.get(code) : null;
    const seat = room?.seats[1];
    if (!isKey(key)) return this.no(line, 'odd');
    if (!room || (room.over && seat?.key !== key) || (seat && seat.key !== key)) { // wrong codes count, and so do full rooms: nobody finds a room by trying
      this.wrong.set(line.address, count && count.until > this.now() ? { ...count, n: count.n + 1 } : { n: 1, until: this.now() + this.max.forget });
      return this.no(line, room && !room.over ? 'full' : 'unknown');
    }
    room.seats[1] ??= { key, line: null };
    this.sit(line, room, 1);
  }

  sit(line, room, seat) {
    if (room.over && room.over.by !== seat) { const { why } = room.over; return this.no(line, why); } // the other one has left meanwhile: this is how they said it
    if (room.over) return this.no(line, 'unknown');
    const old = room.seats[seat].line;
    if (old) { old.room = null; this.shut(old); } // the same player on a new line: the old one is dead and does not know it yet
    line.room = room; line.seat = seat; room.seats[seat].line = line; room.at = this.now();
    const other = room.seats[1 - seat]?.line;
    this.say(line, JSON.stringify({ k: 'in', code: room.code, seat, here: !!other }));
    if (seat === 0 && room.word) { this.say(line, JSON.stringify({ k: 'left', why: room.word })); room.word = null; room.seats[1] = null; }
    if (other) this.say(other, JSON.stringify({ k: 'here' }));
  }

  leave(line, why) {
    const { room, seat } = line, other = room.seats[1 - seat]?.line; why = typeof why === 'string' && /^[a-z]{1,12}$/.test(why) ? why : 'left';
    line.room = null; room.seats[seat].line = null;
    if (other) this.say(other, JSON.stringify({ k: 'left', why }));
    if (seat === 0 && (other || !room.seats[1])) { this.rooms.delete(room.code); if (other) other.room = null; } // the room goes with its host
    else if (seat === 0) room.over = { by: 0, why }; // a guest who is away hears it when they come back
    else if (other) room.seats[1] = null;            // the host may wait for somebody else
    else room.word = why;                            // and if the host is away, the seat stays taken until they have heard it
    this.shut(line);
  }

  /** The transport says that the line is broken. */
  gone(line) {
    if (!this.lines.delete(line)) return;
    line.shut = true;
    const { room, seat } = line; line.room = null;
    if (!room || room.seats[seat]?.line !== line) return;
    room.seats[seat].line = null;
    const other = room.seats[1 - seat]?.line;
    if (other) this.say(other, JSON.stringify({ k: 'gone' })); else room.at = this.now(); // empty from now on
  }

  /** Every second or two: who has fallen silent, and which rooms. */
  sweep() {
    const now = this.now();
    for (const line of [...this.lines]) if (now - line.heard > this.max.dead || (!line.room && now - line.since > this.max.hello)) { const { way } = line; this.gone(line); close(way); }
    for (const room of [...this.rooms.values()]) if (now - room.at > (!room.seats[1] || room.seats.some((s) => s?.line) ? this.max.silent : this.max.empty)) { this.rooms.delete(room.code); for (const s of room.seats) if (s?.line) this.no(s.line, 'quiet'); }
    for (const [address, x] of this.wrong) if (x.until <= now) this.wrong.delete(address);
    return this.lines.size + this.rooms.size > 0;
  }

  say(line, text) { try { line.way.send(text); } catch { /* the transport will say that it is gone */ } }
  no(line, why) { this.say(line, JSON.stringify({ k: 'no', why })); this.shut(line); }
  shut(line) { this.gone(line); close(line.way); }
  code() { let s = ''; while (s.length < 5) for (const b of this.random(8)) if (b < 240 && s.length < 5) s += LETTERS[b % 24]; return s; } // 240 is a multiple of 24: every letter equally likely
}
const close = (way) => { try { way.close(); } catch { /* closed already */ } };
/** An address as it is counted: of the long ones only the part that belongs to one household. */
const net = (a) => { a = String(a ?? ''); return a.includes(':') && !a.includes('.') ? a.split(':').slice(0, 4).join(':') : a; };
