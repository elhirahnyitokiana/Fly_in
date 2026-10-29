1 - path_finder.py : ajout du parametre `banned`

=> path_finder.py, `PathFinder.shortest_path()` : line 24

########################## Old #########################

        penalty: Optional[Callable[[Hub, Hub], int]] = None
    ) -> Optional[list[Hub]]:

########################## New #########################

        penalty: Optional[Callable[[Hub, Hub], int]] = None,
        banned: Optional[set[str]] = None
    ) -> Optional[list[Hub]]:


--------------------------------------------------------------------------------
################################################################################
--------------------------------------------------------------------------------


2 - path_finder.py : ignorer les hubs bannis

=> path_finder.py, `PathFinder.shortest_path()` : line 41

########################## Old #########################

                if neighbor_accessible._cost_zone is None:
                    continue

########################## New #########################

                if neighbor_accessible._cost_zone is None:
                    continue
                if banned is not None and neighbor_accessible._name in banned:
                    continue


--------------------------------------------------------------------------------
################################################################################
--------------------------------------------------------------------------------


3 - planner.py : import de `Zone`

=> planner.py : line 15

########################## Old #########################

from element import Connection, Hub, sort_connection

########################## New #########################

from element import Connection, Hub, Zone, sort_connection


--------------------------------------------------------------------------------
################################################################################
--------------------------------------------------------------------------------


4 - planner.py : lanes de meme cout + affectation en alternance

=> planner.py, `plan()` : line 63

########################## Old #########################

    def plan(self, nb_drones: int) -> Optional[list[list[Hub]]]:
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

########################## New #########################

    def _lanes(self, base: list[Hub]) -> list[list[Hub]]:
        lanes = [base]
        cost = self.path_cost(base)
        banned: set[str] = set()
        while True:
            banned |= {
                h._name for lane in lanes for h in lane
                if h._zone == Zone.RESTRICTED
            }
            other = self._finder.shortest_path(
                self._plan_start, self._plan_end, banned=banned)
            if other is None or other == base or self.path_cost(other) != cost:
                return lanes
            lanes.append(other)

    def plan(self, nb_drones: int) -> Optional[list[list[Hub]]]:
        base = self._finder.shortest_path(self._plan_start, self._plan_end)
        if base is None:
            return None
        lanes = self._lanes(base)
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
