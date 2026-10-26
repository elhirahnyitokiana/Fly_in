#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 11:33:46 by eralaima            #+#    #+#            #
#   Updated: 2026/10/26 10:24:07 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from .element import Hub, Drone, Zone, Connection, sort_connection


class Simulation:
    def __init__(
        self,
        path: list[Hub],
        nb_drones: int,
        connection: dict[tuple[str, str], Connection]
    ) -> None:
        self._drones: list[Drone] = []
        self._path = path
        self._count_turn: int = 0
        self._simul_connection = connection
        self.create_drone(nb_drones, path)

    def create_drone(self, nb_drones: int, path: list[Hub]) -> None:
        for i in range(1, nb_drones + 1):
            drone = Drone(i, path)
            self._drones.append(drone)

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
        actifs = sorted(actifs, key=lambda d: (len(d._path) - d._step, d._id))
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
