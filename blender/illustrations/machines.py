"""Illustrations for the five decks made of machines."""
from . import machines_trooper, machines_racer, machines_pixel, machines_tech, machines_common, machines_fleet

scenes={
    **machines_trooper.scenes,
    **machines_racer.scenes,
    **machines_pixel.scenes,
    **machines_tech.scenes,
    **machines_common.scenes,
    **machines_fleet.scenes,
}
