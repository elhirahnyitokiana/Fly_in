#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 11:33:46 by eralaima            #+#    #+#            #
#   Updated: 2026/11/05 20:51:25 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Moves the drones turn by turn from the start hub to the end hub."""

from element import (
    Hub, Drone, Zone, Connection, sort_connection, StartHub, EndHub)
from termcolor import colored


class Metrics:
    """
    The Metrics class records, for one turn, the movement line
    (e.g. "D1-hub D2-roof1") and the occupancy of the zones and connections
    as "name: [x/y]" (drones now / maximum capacity).
    The start and end hubs are shown as nb_drones/nb_drones.
    The snapshots are kept in memory,
    then used by show() for the --metrics display
    (only the active zones are printed)
    and by the pygame window for --visual.
    """
    def __init__(
        self,
        moves: list[str],
        hubs: dict[str, tuple[int, int | None]],
        link: dict[tuple[str, str], tuple[int, int]]
    ) -> None:
        """
        Create Metrics as an object, it will be used by the flag --metrics.
        It needs list of all moves, all hubs, and all link.
        """
        self._moves = moves
        self._metric_hubs = hubs
        self._metric_link = link
        self._color: dict[str, str] = {}

    def set_color(self, hubs: dict[str, Hub]) -> None:
        """Assign color of hub from the map into the dict of metric."""
        self._color = {
            n: h._color for n, h in hubs.items() if h._color is not None}

    @staticmethod
    def create_metric(
        hubs: dict[str, Hub],
        connection: dict[tuple[str, str], Connection],
        nb_drones: int
    ) -> tuple[
        dict[str, tuple[int, int | None]],
        dict[tuple[str, str], tuple[int, int]]
    ]:
        """Create and store a snapshot for link and for hub."""
        snapshot_hub: dict[str, tuple[int, int | None]] = {}
        capacity: int | None = None
        for name, hub in hubs.items():
            occup = hub._occupancy
            if isinstance(hub, StartHub) or isinstance(hub, EndHub):
                capacity = nb_drones
            else:
                capacity = hub._max_drone
            snapshot_hub[name] = (occup, capacity)
        snapshot_link: dict[tuple[str, str], tuple[int, int]] = {}
        for l_name, link in connection.items():
            snapshot_link[l_name] = (link._link_occupancy, link._max_capacity)
        return snapshot_hub, snapshot_link

    def show(self) -> None:
        """Display all the information in metric dictionnary."""
        print(colored(f"TOUR: \t{" ".join(self._moves)}", 'magenta'))
        for name, (occup, capacity) in self._metric_hubs.items():
            if occup > 0:
                try:
                    print(colored(
                            f"ZONE {name}: [{occup}/{capacity}]",
                            self._color[name]
                        ))
                except Exception:
                    print(colored(
                        f"ZONE {name}: [{occup}/{capacity}]", 'blue'
                    ))
        for (a, b), (occup, capacity) in self._metric_link.items():
            if occup > 0:
                print(colored(
                    f"CONNECTION {a}-{b}: [{occup}/{capacity}]", 'cyan'
                ))
        print()


class Simulation:
    """
    Define the Simulation,
    moves the drones turn by turn along their paths,
    respecting the capacities of zones and links,
    until all have arrived.
    """
    def __init__(
        self,
        path: list[list[Hub]],
        connection: dict[tuple[str, str], Connection]
    ) -> None:
        """
        Create the Simulation as an object,
        It needs the list of all drones, all the paths, all connections,
        and counts the total number of turns.
        """
        self._drones: list[Drone] = []
        self._path = path
        self._count_turn: int = 0
        self._simul_connection = connection
        self.create_drone(path)

    def create_drone(self, paths: list[list[Hub]]) -> None:
        """Create each drone with its ID, and its own path."""
        for i, path in enumerate(paths, 1):
            drone = Drone(i, path)
            self._drones.append(drone)
            path[0].enter()

    def sort_step(self, drone: Drone) -> tuple[int, ...]:
        """
        Sort key of a drone: flying drones first
        (closest to the end), then waiting drones (longest path first).
        """
        reste = len(drone._path) - drone._step
        if drone._step > 0:
            return (0, reste, drone._id)
        return (1, -reste, drone._id)

    def move_by_turn(self) -> list[str]:
        """
        Each drone follows the path given by the planner.
        At each turn, the drones are processed from the furthest to the
        closest to the end, so a zone freed by a drone can be used by the one
        behind it in the same turn.
        A drone moves only if the next zone has a free slot (max_drones) and
        the link has a free slot (max_link_capacity); the start and end hubs
        have no limit.
        A move to a restricted zone takes 2 turns: the drone stays on the link
        during the flight, which keeps the link occupied.
        The occupancy of the zones and links is updated on each move (enter and
        leave), and the occupancy of the links is reset at the start of each
        turn.
        Each turn produces one movement line (e.g. "D1-hub D2-roof1").
        """
        move: list[str] = []
        has_moved: set[int] = set()
        for connex in self._simul_connection.values():
            connex.init_link_occupancy()
        for drone in self._drones:
            if drone._through is not None:
                drone._through.add_occupancy()
                n_hub = drone._path[drone._step + 1]
                drone.move_to(n_hub)
                if n_hub is drone._path[-1]:
                    drone._is_arrived = True
                drone._through = None
                move.append(f"D{drone._id}-" + n_hub._name)
                has_moved.add(drone._id)
        actifs = [
            actif for actif in self._drones if not
            actif._is_arrived and actif._id not in has_moved]
        actifs = sorted(actifs, key=self.sort_step)
        for drone in actifs:
            c_hub = drone._on
            n_hub = drone._path[drone._step + 1]
            link = self._simul_connection[sort_connection(
                c_hub._name, n_hub._name)]
            if n_hub.liberate() and link.is_free():
                c_hub.leave()
                n_hub.enter()
                link.add_occupancy()
                if n_hub._zone == Zone.RESTRICTED:
                    drone._through = link
                    move.append(f"D{drone._id}-{c_hub._name}-{n_hub._name}")
                else:
                    drone.move_to(n_hub)
                    if n_hub is drone._path[-1]:
                        drone._is_arrived = True
                    move.append(f"D{drone._id}-" + n_hub._name)
        self._count_turn += 1
        return move
