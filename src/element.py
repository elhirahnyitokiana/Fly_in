#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   element.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/20 13:45:02 by eralaima            #+#    #+#            #
#   Updated: 2026/10/27 09:01:38 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from typing import Optional
from enum import Enum


"""Enumerate all type of zone"""


class Zone(str, Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

    def cost_estimate(type_zone: "Zone") -> Optional[int]:
        if type_zone == Zone.NORMAL:
            return 1
        elif type_zone == Zone.PRIORITY:
            return 1
        elif type_zone == Zone.RESTRICTED:
            return 2
        elif type_zone == Zone.BLOCKED:
            return None


"""
Define the hub class with name, coordonate,
type of zone, metadata and list of neighbors
"""


class Hub:
    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Zone = Zone.NORMAL,
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        self._name = name
        self._coordonate = coordonate
        self._color = color
        self._max_drone = max_drone
        self._occupancy: int = 0
        self._free: bool = True
        self.init_occupancy()
        self._zone = zone
        self._cost_zone: Optional[int] = None
        self._neighbor: list[Hub] = []
        self._neighbor_accessible: list[Hub] = []

    def sort_neighbor(self) -> list["Hub"]:
        result = []
        for neighbor in self._neighbor:
            if Zone.cost_estimate(neighbor._zone) is not None:
                result.append(neighbor)
        return result

    def set_neighbor_accessible(self) -> None:
        self._neighbor_accessible.extend(self.sort_neighbor())

    def set_cost_zone(self) -> None:
        self._cost_zone = Zone.cost_estimate(self._zone)

    def init_occupancy(self) -> None:
        self._occupancy = 0

    def liberate(self) -> bool:
        if self._max_drone is not None:
            return self._occupancy < self._max_drone
        return True

    def enter(self) -> None:
        self._occupancy += 1

    def leave(self) -> None:
        self._occupancy -= 1

    def show(self) -> None:
        print("--- Informations du Hub ---")
        print(f"Nom : {self._name}")
        print(f"Coordonnées : {self._coordonate}")
        print(f"Neighbors: {[n._name for n in self._neighbor]}")
        print(f"Couleur : {getattr(self, '_color', 'N/A')}")
        print(f"Max Drones : {getattr(self, '_max_drone', 'N/A')}")
        print(f"Zone : {self._zone} cost: {self._cost_zone}")
        print(f"Neighbors accessible:"
              f"{[n._name for n in self._neighbor_accessible]}")


"""Define StartHub class like hub class with the same parameters"""


class StartHub(Hub):
    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Zone = Zone.NORMAL,
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        super().__init__(name, coordonate, zone, max_drone, color)

    def liberate(self) -> bool:
        return True


"""Define EndHub class like hub class with the same parameters"""


class EndHub(Hub):
    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Zone = Zone.NORMAL,
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        super().__init__(name, coordonate, zone, max_drone, color)

    def liberate(self) -> bool:
        return True


def sort_connection(zone_a: str, zone_b: str) -> tuple[str, str]:
    a, b = sorted([zone_a, zone_b])
    return (a, b)


"""Assign zone to instance of connection and add each other in neighbor"""


class Connection:
    def __init__(
        self,
        list_connection: tuple[Hub, Hub],
        max_capacity: int = 1
    ):
        self._zone_a = list_connection[0]
        self._zone_b = list_connection[1]
        self._max_capacity = max_capacity
        self._link_occupancy: int = 0

    def add_to_neighbor(self) -> None:
        self._zone_a._neighbor.append(self._zone_b)
        self._zone_b._neighbor.append(self._zone_a)

    def init_link_occupancy(self) -> None:
        self._link_occupancy = 0

    def add_occupancy(self) -> None:
        self._link_occupancy += 1

    def is_free(self) -> bool:
        if self._link_occupancy < self._max_capacity:
            return True
        return False


"""Define drone class with id, the current hub and the destinated hub"""


class Drone:
    def __init__(
        self,
        _id: int,
        path: list[Hub]
    ):
        self._id = _id
        self._on = path[0]
        self._through: Optional[Connection] = None
        self._is_arrived = False
        self._step: int = 0
        self._path = path

    def move_to(self, hub: Hub) -> None:
        self._on = hub
        self._step += 1
