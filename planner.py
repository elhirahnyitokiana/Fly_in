#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   planner.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/26 10:51:57 by eralaima            #+#    #+#            #
#   Updated: 2026/11/05 10:19:55 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Spreads the drones over several paths to minimize the number of turns."""

from .path_finder import PathFinder
from .element import Connection, Hub, Zone, sort_connection
from typing import Optional


class Planner:
    """Define Planner, it gives each drone its own path."""
    def __init__(
        self,
        hubs: dict[str, Hub],
        connection: dict[tuple[str, str], Connection],
        start: Hub,
        end: Hub
    ) -> None:
        """
        Create Planner as an object;
        it needs all information about connections, hubs,
        the PathFinder to know which path is already reserved.
        """
        self._plan_hubs = hubs
        self._plan_connection = connection
        self._plan_start = start
        self._plan_end = end
        self._path_reserved: dict[str, int] = {}
        self._link_reserved: dict[tuple[str, str], int] = {}
        self._finder = PathFinder(hubs)

    def _penalty(self, a: Hub, b: Hub) -> int:
        """
        Return usage // capacity of a zone or link,
        used as a cost penalty for busy routes.
        """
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
        """
        Store a link in link_reserved if it's already used,
        both for the path.
        """
        for a, b in zip(path, path[1:]):
            pair = sort_connection(a._name, b._name)
            self._link_reserved[pair] = self._link_reserved.get(pair, 0) + 1
        for hub in path[1:]:
            self._path_reserved[hub._name] = self._path_reserved.get(
                hub._name, 0) + 1

    def path_cost(self, path: list[Hub]) -> int:
        """
        Return the total turns of a path
        (sum of the zone costs, start excluded).
        """
        result = 0
        for hub in path[1:]:
            if hub._cost_zone is not None:
                result += hub._cost_zone
        return result

    def lane(self, base: list[Hub]) -> list[list[Hub]]:
        """
        Return the base path
        and the alternative paths with the same cost.
        """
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
        """
        Find the shortest path using PathFinder;
        find all lanes based on this path,
        Spread a path for each drone; save the path already used,
        return all paths sorted.
        """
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
