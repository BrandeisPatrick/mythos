// The same hall on this machine, without any package: node server/room/local.mjs [--port 8787] [--test]
// It listens on 127.0.0.1 only. The game calls it with  -relay ws://127.0.0.1:8787/room
// --test adds http://127.0.0.1:PORT/test/rooms (which rooms there are) and /test/cut?code=ACDEF&seat=1&for=5 (the line of a seat breaks without a word and stays broken for so many seconds).
import http from 'node:http';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { Hall } from './hall.js';

const MAGIC = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11', LARGEST = 8192;

/** One frame from the server: never masked. */
export function frame(kind, body = Buffer.alloc(0)) {
  const n = body.length, head = n < 126 ? Buffer.from([0x80 | kind, n]) : n < 65536 ? Buffer.from([0x80 | kind, 126, n >> 8, n & 255]) : null;
  if (!head) throw new Error('too long');
  return Buffer.concat([head, body]);
}

/** Reads the frames of a browser or game out of the bytes as they come. on: { text(t), ping(body), end() }; whatever is against the rules ends it. */
export function reader(on) {
  let rest = Buffer.alloc(0), parts = [], over = false;
  const end = () => { if (!over) { over = true; on.end(); } };
  return (bytes) => {
    if (over) return;
    rest = Buffer.concat([rest, bytes]);
    while (!over && rest.length >= 2) {
      const last = rest[0] & 0x80, kind = rest[0] & 15, masked = rest[1] & 0x80; let n = rest[1] & 127, at = 2;
      if (rest[0] & 0x70 || !masked || n === 127 || (kind > 7 && (n > 125 || !last))) return end();
      if (n === 126) { if (rest.length < 4) return; n = rest.readUInt16BE(2); at = 4; }
      if (n > LARGEST) return end();
      if (rest.length < at + 4 + n) return;
      const mask = rest.subarray(at, at + 4), body = Buffer.from(rest.subarray(at + 4, at + 4 + n)); for (let i = 0; i < n; i++) body[i] ^= mask[i & 3];
      rest = rest.subarray(at + 4 + n);
      if (kind === 8) return end();
      if (kind === 9) { on.ping(body); continue; }
      if (kind === 10) continue;
      if (kind === 1 ? parts.length : kind === 0 ? !parts.length : true) return end(); // only whole texts, in one piece or several
      parts.push(body);
      if (parts.reduce((s, p) => s + p.length, 0) > LARGEST) return end();
      if (last) { const t = Buffer.concat(parts).toString('utf8'); parts = []; on.text(t); }
    }
  };
}

export function serve({ port = 8787, test = false, limits = {}, sweep = 1000 } = {}) {
  const hall = new Hall({ limits }), broken = new Map(), sockets = new Set();
  const server = http.createServer((q, a) => {
    const url = new URL(q.url, 'http://local'), tell = (code, x) => { a.writeHead(code, { 'Content-Type': 'application/json' }); a.end(JSON.stringify(x)); };
    if (test && url.pathname === '/test/rooms') return tell(200, [...hall.rooms.values()].map((r) => ({ code: r.code, seats: r.seats.map((s) => !!s?.line), over: r.over })));
    if (test && url.pathname === '/test/cut') {
      const seat = hall.rooms.get(url.searchParams.get('code'))?.seats[Number(url.searchParams.get('seat'))]; if (!seat?.line) return tell(404, 'nobody there');
      broken.set(seat.key, Date.now() + 1000 * Number(url.searchParams.get('for') ?? 0)); seat.line.way.drop(); return tell(200, 'cut');
    }
    a.writeHead(404); a.end();
  });
  server.on('upgrade', (q, socket, head) => {
    const key = q.headers['sec-websocket-key'];
    if (new URL(q.url, 'http://local').pathname !== '/room' || q.headers.upgrade?.toLowerCase() !== 'websocket' || !key || q.headers['sec-websocket-version'] !== '13') return socket.end('HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n');
    socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${createHash('sha1').update(key + MAGIC).digest('base64')}\r\n\r\n`);
    socket.setNoDelay(true); sockets.add(socket);
    const write = (b) => { if (!socket.destroyed && socket.writable) socket.write(b); };
    const line = hall.enter({ send: (t) => write(frame(1, Buffer.from(t))), close: () => { write(frame(8, Buffer.from([3, 232]))); socket.end(); setTimeout(() => socket.destroy(), 500).unref(); }, drop: () => socket.destroy() }, socket.remoteAddress);
    const read = reader({
      text: (t) => { if (test) for (const [k, until] of broken) if (t.includes(k) && Date.now() < until) return socket.destroy(); line.hear(t); },
      ping: (b) => write(frame(10, b)), end: () => { write(frame(8, Buffer.from([3, 232]))); socket.end(); line.gone(); },
    });
    socket.on('data', read); socket.on('close', () => { sockets.delete(socket); line.gone(); }); socket.on('error', () => socket.destroy());
    if (head.length) read(head);
  });
  const beat = setInterval(() => hall.sweep(), sweep);
  return new Promise((ok, no) => { server.on('error', no); server.listen(port, '127.0.0.1', () => ok({ hall, port: server.address().port, close: () => { clearInterval(beat); for (const s of sockets) s.destroy(); return new Promise((done) => server.close(done)); } })); });
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const at = process.argv.indexOf('--port'), test = process.argv.includes('--test'); // in a test the computer plays faster than any person
  const { port } = await serve({ port: at > 0 ? Number(process.argv[at + 1]) : 8787, test, limits: test ? { burst: 1e6, wrong: 1e6 } : {} });
  console.log(`The rooms are open: ws://127.0.0.1:${port}/room`);
}
