// The hall on Cloudflare: one Durable Object holds all rooms in memory. Nothing is written to its storage and nothing is logged.
// One object is enough by far (each duel says a word every few seconds), and it can never cost more than one object that is awake all day.
import { Hall } from './hall.js';

export class RoomHall {
  hall = new Hall();
  fetch(request) {
    const { 0: theirs, 1: ours } = new WebSocketPair();
    ours.accept();
    const line = this.hall.enter({ send: (t) => ours.send(t), close: () => ours.close(1000) }, request.headers.get('CF-Connecting-IP') ?? '');
    ours.addEventListener('message', (e) => line.hear(e.data));
    ours.addEventListener('close', () => { line.gone(); try { ours.close(1000); } catch { /* it is closed */ } });
    ours.addEventListener('error', () => line.gone());
    this.beat ??= setInterval(() => { if (!this.hall.sweep()) { clearInterval(this.beat); this.beat = null; } }, 2000); // asleep as soon as nobody is here
    return new Response(null, { status: 101, webSocket: theirs });
  }
}

export default {
  fetch(request, env) {
    if (new URL(request.url).pathname !== '/room') return new Response('Nothing here.', { status: 404 });
    if (request.headers.get('Upgrade')?.toLowerCase() !== 'websocket') return new Response('The rooms of Mythos. The game calls here.', { status: 426 });
    return env.HALL.get(env.HALL.idFromName('hall')).fetch(request);
  },
};
