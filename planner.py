#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   planner.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/26 10:51:57 by eralaima            #+#    #+#            #
#   Updated: 2026/10/30 00:41:51 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from path_finder import PathFinder
from element import Connection, Hub, Zone, sort_connection
from typing import Optional


class Planner:
    def __init__(
        self,
        hubs: dict[str, Hub],
        connection: dict[tuple[str, str], Connection],
        start: Hub,
        end: Hub
    ) -> None:
        self._plan_hubs = hubs
        self._plan_connection = connection
        self._plan_start = start
        self._plan_end = end
        self._path_reserved: dict[str, int] = {}
        self._link_reserved: dict[tuple[str, str], int] = {}
        self._finder = PathFinder(hubs)

    def _penalty(self, a: Hub, b: Hub) -> int:
        pair = sort_connection(a._name, b._name)
        link = self._plan_connection[pair]
        link_usage = self._link_reserved.get(pair, 0)
        link_penalty = link_usage // link._max_capacity
        if b is self._plan_start or b is self._plan_end:
            hub_penalty = 0
        else:
            if b._max_drone is not None:
                hub_penalty = self._path_reserved.get(
                    b._name, 0) // b._max_drone
        return max(link_penalty, hub_penalty)

    def save_path(self, path: list[Hub]) -> None:
        for a, b in zip(path, path[1:]):
            pair = sort_connection(a._name, b._name)
            self._link_reserved[pair] = self._link_reserved.get(pair, 0) + 1
        for hub in path[1:]:
            self._path_reserved[hub._name] = self._path_reserved.get(
                hub._name, 0) + 1

    def path_cost(self, path: list[Hub]) -> int:
        result = 0
        for hub in path[1:]:
            if hub._cost_zone is not None:
                result += hub._cost_zone
        return result

    def lane(self, base: list[Hub]) -> list[list[Hub]]:
        lanes = [base]
        cost = self.path_cost(base)
        banned: set[str] = set()
        while True:
            banned |= {
                hub._name for lane in lanes for hub in lane
                if hub._zone == Zone.RESTRICTED
            }
            other = self._finder.shortest_path(
                self._plan_start, self._plan_end, None, banned)
            if other is None or other == base or self.path_cost(other) != cost:
                return lanes
            lanes.append(other)

    def plan(self, nb_drones: int) -> Optional[list[list[Hub]]]:
        base = self._finder.shortest_path(self._plan_start, self._plan_end)
        if base is None:
            return None
        lanes = self.lane(base)
        if len(lanes) > 1:
            return [lanes[i % len(lanes)] for i in range(nb_drones)]
        paths: list[list[Hub]] = []
        for _ in range(nb_drones):
            path = self._finder.shortest_path(
                self._plan_start, self._plan_end, self._penalty)
            if path is None:
                return None
            self.save_path(path)
            paths.append(path)
        paths.sort(key=self.path_cost, reverse=True)
        return paths
