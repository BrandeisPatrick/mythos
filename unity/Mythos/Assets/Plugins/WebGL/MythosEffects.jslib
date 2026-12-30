// Unity sends cue names to the Web Audio mixer.
mergeInto(LibraryManager.library, {
  MythosPlayEffect: function(name) {
    var bus = globalThis.mythosEffects;
    if (!bus) return;
    if (name) bus.play(UTF8ToString(name));
    else bus.hush(0.02);
  }
});
