// Web player integration for display scaling and the Web Audio mixer.
mergeInto(LibraryManager.library, {
  MythosShowDownloads: function(visible) {
    var show = globalThis.mythosShowDownloads;
    if (show) show(!!visible);
  },
  MythosCanvasScale: function() {
    var canvas = Module['canvas'];
    return canvas && canvas.clientWidth ? canvas.width / canvas.clientWidth : 1;
  },
  MythosPlayEffect: function(name) {
    var bus = globalThis.mythosEffects;
    if (!bus) return;
    if (name) bus.play(UTF8ToString(name));
    else bus.hush(0.02);
  }
});
