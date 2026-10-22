#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 11:33:46 by eralaima            #+#    #+#            #
#   Updated: 2026/10/22 15:34:42 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from .element import Hub, Drone, Connection, sort_connection


class Simulation:
    def __init__(self, path: list[Hub], nb_drones: int, connection: dict[tuple[str, str], Connection]) -> None:
        self._drones: list[Drone] = []
        self._path = path
        self._count_turn: int = 0
        self._simul_connection = connection
        self.create_drone(nb_drones, path[0])
        
    def create_drone(self, nb_drones: int, start: Hub) -> None:
        for i in range(1, nb_drones + 1):
            drone = Drone(i, start, None)
            self._drones.append(drone)      

    def move_by_turn(self) -> list[str]:
        move = []
        drone = self._drones[0]
        c_hub = drone._on
        n_hub = self._path[drone._step + 1]
        link = self._simul_connection[sort_connection(c_hub._name, n_hub._name)]
        if n_hub._free and link.is_free():
            c_hub.get_in()
            n_hub.get_out()
            link.add_occupancy()
            drone.move_to(n_hub)
            print(drone._on._name, drone._step)
            return ["D1-" + n_hub._name]
        return []
            