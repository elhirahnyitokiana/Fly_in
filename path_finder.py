#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   path_finder.py                                       :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 09:25:28 by eralaima            #+#    #+#            #
#   Updated: 2026/10/28 06:25:41 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from element import Hub, Zone
from typing import Optional
from collections.abc import Callable
import heapq


class PathFinder:
    def __init__(self, hubs: dict[str, Hub]) -> None:
        self._hubs = hubs

    def shortest_path(
        self,
        start: Hub,
        end: Hub,
        penalty: Optional[Callable[[Hub, Hub], int]] = None,
        banned: Optional[set[str]] = None
    ) -> Optional[list[Hub]]:
        best: dict[str, tuple[int, int]] = {}
        prev: dict[str, str] = {}
        queue: list[tuple[tuple[int, int], str]] = []
        best[start._name] = (0, 0)
        queue.append(((0, 0), start._name))
        while queue:
            charge, name = heapq.heappop(queue)
            if charge > best[name]:
                continue
            if name == end._name:
                break
            for neighbor_accessible in self._hubs[name]._neighbor_accessible:
                if neighbor_accessible._cost_zone is None:
                    continue
                if banned is not None and neighbor_accessible._name in banned:
                    continue
                turn = neighbor_accessible._cost_zone
                if penalty is not None:
                    turn += penalty(self._hubs[name], neighbor_accessible)
                new = (
                    charge[0] + turn,
                    charge[1] + (
                        0 if neighbor_accessible._zone == Zone.PRIORITY else 1)
                        )
                if (neighbor_accessible._name not in best.keys() or new < best[
                        neighbor_accessible._name]):
                    best[neighbor_accessible._name] = new
                    prev[neighbor_accessible._name] = name
                    heapq.heappush(queue, (new, neighbor_accessible._name))
        if end._name not in best.keys():
            return None
        path: list[Hub] = []
        current: Optional[str] = end._name
        while current is not None:
            path.append(self._hubs[current])
            current = prev.get(current)
        path.reverse()
        return path
