#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 11:33:46 by eralaima            #+#    #+#            #
#   Updated: 2026/11/05 08:06:46 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from element import (
    Hub, Drone, Zone, Connection, sort_connection, StartHub, EndHub)


class Metrics:
    def __init__(
        self,
        moves: list[str],
        hubs: dict[str, tuple[int, int]],
        link: dict[tuple[str, str], tuple[int, int]]
    ) -> None:
        self._moves = moves
        self._metric_hubs = hubs
        self._metric_link = link

    @staticmethod
    def create_metric(
        hubs: dict[str, Hub],
        connection: dict[tuple[str, str], Connection],
        nb_drones: int
    ) -> tuple[
        dict[str, tuple[int, int]],
        dict[tuple[str, str], tuple[int, int]]
    ]:
        snapshot_hub: dict[str, tuple[int, int]] = {}
        for name, hub in hubs.items():
            occup = hub._occupancy
            if isinstance(hub, StartHub) or isinstance(hub, EndHub):
                capacity = nb_drones
            else:
                capacity = hub._max_drone
            snapshot_hub[name] = (occup, capacity)
        snapshot_link: dict[tuple[str, str], tuple[int, int]] = {}
        for name, link in connection.items():
            snapshot_link[name] = (link._link_occupancy, link._max_capacity)
        return snapshot_hub, snapshot_link

    def show(self) -> None:
        print(f"TOUR: \t{" ".join(self._moves)}")
        for name, (occup, capacity) in self._metric_hubs.items():
            if occup > 0:
                print(f"ZONE {name}: [{occup}/{capacity}]")
        for (a, b), (occup, capacity) in self._metric_link.items():
            if occup > 0:
                print(f"CONNECTION {a}-{b}: [{occup}/{capacity}]")
        print()


class Simulation:
    def __init__(
        self,
        path: list[list[Hub]],
        connection: dict[tuple[str, str], Connection]
    ) -> None:
        self._drones: list[Drone] = []
        self._path = path
        self._count_turn: int = 0
        self._simul_connection = connection
        self.create_drone(path)

    def create_drone(self, paths: list[list[Hub]]) -> None:
        for i, path in enumerate(paths, 1):
            drone = Drone(i, path)
            self._drones.append(drone)
            path[0].enter()

    def sort_step(self, drone: Drone) -> tuple[int, ...]:
        reste = len(drone._path) - drone._step
        if drone._step > 0:
            return (0, reste, drone._id)
        return (1, -reste, drone._id)

    def move_by_turn(self) -> list[str]:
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
