// Does this browser have a mouse, or a finger?
mergeInto(LibraryManager.library, {
  MythosHasMouse: function() { return matchMedia('(any-pointer:fine)').matches ? 1 : 0; }
});
