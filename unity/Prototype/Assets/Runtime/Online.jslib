// The line to the relay in a browser. Texts wait in a list until the game asks for them.
mergeInto(LibraryManager.library, {
  $MythosWires: [],
  MythosWireOpen__deps: ['$MythosWires'],
  MythosWireOpen: function (url) {
    var wire = { state: 0, came: [], socket: null };
    try {
      wire.socket = new WebSocket(UTF8ToString(url));
      wire.socket.onopen = function () { wire.state = 1; };
      wire.socket.onmessage = function (e) { if (typeof e.data === 'string') wire.came.push(e.data); };
      wire.socket.onclose = wire.socket.onerror = function () { wire.state = 2; };
    } catch (e) { wire.state = 2; }
    return MythosWires.push(wire) - 1;
  },
  MythosWireState__deps: ['$MythosWires'],
  MythosWireState: function (id) { var wire = MythosWires[id]; return wire.state === 2 && wire.came.length ? 1 : wire.state; },
  MythosWireSend__deps: ['$MythosWires'],
  MythosWireSend: function (id, text) { var wire = MythosWires[id]; if (wire.state === 1 && wire.socket.readyState === 1) wire.socket.send(UTF8ToString(text)); },
  MythosWireRead__deps: ['$MythosWires'],
  MythosWireRead: function (id) {
    var text = MythosWires[id].came.shift() || '', size = lengthBytesUTF8(text) + 1, at = _malloc(size);
    stringToUTF8(text, at, size);
    return at;
  },
  MythosWireClose__deps: ['$MythosWires'],
  MythosWireClose: function (id) { var wire = MythosWires[id]; wire.came = []; if (wire.socket && wire.socket.readyState < 2) wire.socket.close(1000); wire.state = 2; }
});
