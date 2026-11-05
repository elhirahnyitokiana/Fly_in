#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   element.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/20 13:45:02 by eralaima            #+#    #+#            #
#   Updated: 2026/11/05 09:34:15 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Create all element: hub, zone, drone, connection."""
from typing import Optional
from enum import Enum


class Zone(str, Enum):
    """
    Enumerate all types of zones along with
    the number of turns for each zone.
    """

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

    def cost_estimate(type_zone: "Zone") -> Optional[int]:
        """Calculate the cost estimate for each zone based on its type."""
        if type_zone == Zone.NORMAL:
            return 1
        elif type_zone == Zone.PRIORITY:
            return 1
        elif type_zone == Zone.RESTRICTED:
            return 2
        elif type_zone == Zone.BLOCKED:
            return None


class Hub:
    """
    Define the hub class with name, coordinate,
    type of zone, metadata, and list of neighbors.
    """

    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Zone = Zone.NORMAL,
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        """
        Create a hub as an object, with name,
        coordinates, metadata, cost of zone, list of neighbors.
        """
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
        """Sort the neighbors, excluding the blocked zone."""
        result = []
        for neighbor in self._neighbor:
            if Zone.cost_estimate(neighbor._zone) is not None:
                result.append(neighbor)
        return result

    def set_neighbor_accessible(self) -> None:
        """Add the neighbors, sorted, as accessible neighbors."""
        self._neighbor_accessible.extend(self.sort_neighbor())

    def set_cost_zone(self) -> None:
        """Setter for the cost of zone."""
        self._cost_zone = Zone.cost_estimate(self._zone)

    def init_occupancy(self) -> None:
        """Initialize the number of occupancy to zero."""
        self._occupancy = 0

    def liberate(self) -> bool:
        """Check if a hub is free to receive a drone."""
        if self._max_drone is not None:
            return self._occupancy < self._max_drone
        return True

    def enter(self) -> None:
        """
        Add one drone to this zone's occupancy counter,
        so the simulation knows the zone is one slot fuller.
        """
        self._occupancy += 1

    def leave(self) -> None:
        """
        Remove one drone from this zone's occupancy counter,
        to free a slot once the drone has left.
        """
        self._occupancy -= 1


class StartHub(Hub):
    """
    Define the StartHub class like
    the Hub class with the same parameters.
    """

    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Zone = Zone.NORMAL,
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        """
        Create the StartHub as an object like
        the Hub class with the same parameters.
        """
        super().__init__(name, coordonate, zone, max_drone, color)

    def liberate(self) -> bool:
        """A start hub is always available to receive a drone."""
        return True


class EndHub(Hub):
    """Define the EndHub class like the Hub class with the same parameters."""

    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Zone = Zone.NORMAL,
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        """
        Create the EndHub as an object like
        the previous Hub class with the same parameters.
        """
        super().__init__(name, coordonate, zone, max_drone, color)

    def liberate(self) -> bool:
        """An end hub is always available to receive a drone."""
        return True


def sort_connection(zone_a: str, zone_b: str) -> tuple[str, str]:
    """
    Return the two zone names sorted alphabetically,
    so "A-B" and "B-A" give the same dict key.
    """
    a, b = sorted([zone_a, zone_b])
    return (a, b)


class Connection:
    """
    Assign a zone to the connection instance,
    and add each other as neighbors.
    """

    def __init__(
        self,
        list_connection: tuple[Hub, Hub],
        max_capacity: int = 1
    ):
        """
        Create a connection as an object with its zone_a,
        zone_b, max_link_capacity and a counter link_occupancy
        to count how many drones occupy the link.
        """
        self._zone_a = list_connection[0]
        self._zone_b = list_connection[1]
        self._max_capacity = max_capacity
        self._link_occupancy: int = 0

    def add_to_neighbor(self) -> None:
        """Add each other to their neighbors' lists."""
        self._zone_a._neighbor.append(self._zone_b)
        self._zone_b._neighbor.append(self._zone_a)

    def init_link_occupancy(self) -> None:
        """Initialize the counter occupancy to zero."""
        self._link_occupancy = 0

    def add_occupancy(self) -> None:
        """Add one drone to this link's occupancy counter."""
        self._link_occupancy += 1

    def is_free(self) -> bool:
        """Check if a link is free to receive a drone."""
        if self._link_occupancy < self._max_capacity:
            return True
        return False


class Drone:
    """Define drone class."""

    def __init__(
        self,
        _id: int,
        path: list[Hub]
    ):
        """
        Create a drone as an object with an ID, the current hub,
        the destination hub, and especially its own path.
        """
        self._id = _id
        self._on = path[0]
        self._through: Optional[Connection] = None
        self._is_arrived = False
        self._step: int = 0
        self._path = path

    def move_to(self, hub: Hub) -> None:
        """Move the drone to `hub` and advance its path index by one."""
        self._on = hub
        self._step += 1
