#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 09:25:20 by eralaima            #+#    #+#            #
#   Updated: 2026/10/22 15:34:27 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from .parser import parse_file
from .path_finder import PathFinder
from .exception import ConfigError
from .element import Drone, Connection
from .simulation import Simulation
import sys

if __name__ == "__main__":
    file_name = sys.argv[1]
    try:
        config = parse_file(file_name)
        nb_drones = config._nb_drone
        find_path = PathFinder(config._hubs)
        if config._start_hub is not None and config._end_hub is not None:
            path = find_path.shortest_path(config._start_hub, config._end_hub)
        if path is None:
            print("Can't find a path")
        else:
            print([p._name for p in path])
        simulation = Simulation(path, nb_drones, config._connection)
        print(simulation.move_by_turn())
        print(simulation.move_by_turn())
        print(simulation.move_by_turn())
        # for d in simulation._drones:
        #     print(d._id, d._on._name)
    except ConfigError as e:
        print(f"Error: {e}")
        sys.exit(1)
