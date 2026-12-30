"""Painted scenes for the temple, longships, river, books and knots."""
from . import legends_myth, legends_norse, legends_egypt, legends_magician, legends_topology, legends_common

scenes = {**legends_myth.scenes, **legends_norse.scenes, **legends_egypt.scenes, **legends_magician.scenes, **legends_topology.scenes, **legends_common.scenes}
