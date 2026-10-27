#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 09:25:20 by eralaima            #+#    #+#            #
#   Updated: 2026/10/27 13:23:11 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from .parser import parse_file
from .exception import ConfigError
from .planner import Planner
from .simulation import Simulation
import sys

if __name__ == "__main__":
    file_name = sys.argv[1]
    try:
        config = parse_file(file_name)
        nb_drones = config._nb_drone
        if config._start_hub is not None and config._end_hub is not None:
            planner = Planner(
                config._hubs, config._connection,
                config._start_hub, config._end_hub)
        path_by_plan = planner.plan(nb_drones)
        if path_by_plan is None:
            print("Can't find a path")
        else:
            simulation = Simulation(path_by_plan, config._connection)
            while any(not d._is_arrived for d in simulation._drones):
                moves = simulation.move_by_turn()
                if not moves:
                    raise ConfigError("One drone is bloqued")
                print(" ".join(moves))
            print(simulation._count_turn)
    except ConfigError as e:
        print(f"Error: {e}")
        sys.exit(1)
