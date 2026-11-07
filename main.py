#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 09:25:20 by eralaima            #+#    #+#            #
#   Updated: 2026/11/07 11:09:18 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""
Parses the map file and CLI flags (--metrics, --visual),
runs the drone simulation, then prints the turns,
the metrics or opens the pygame window.
"""

from parser import parse_file
from exception import ConfigError
from planner import Planner
from simulation import Simulation, Metrics
from vizualization import Visual
import sys
from argparse import ArgumentParser, Namespace


def parse_arg(arg_to_read: list[str]) -> Namespace:
    """
    Parse the flag argument, like `metrics`,
    for displaying more information about each tour
    and `visual` for Pygame visualization
    """
    arg_parse = ArgumentParser(description="Fly-in simulation loading...")
    arg_parse.add_argument('--metrics', action='store_true')
    arg_parse.add_argument('--visual', action='store_true')
    return arg_parse.parse_args(arg_to_read)


if __name__ == "__main__":
    """
    Read the map file name (sys.argv) and the flags (argparse).
    Parse the file into hubs and connections (parse_file); a ConfigError
    stops the program with a clear message if the map is invalid.
    Plan the paths of the drones (PathFinder + planner), spread over
    several routes to minimize the number of turns.
    Run the simulation turn by turn, respecting zone and link capacities,
    and print one movement line per turn (e.g. "D1-hub D2-roof1").
    """
    try:
        args = parse_arg(sys.argv[2:])
        file_name = sys.argv[1]
        config = parse_file(file_name)
        nb_drones = config._nb_drone
        if config._start_hub is not None and config._end_hub is not None:
            planner = Planner(
                config._hubs, config._connection,
                config._start_hub, config._end_hub)
        path_by_plan = planner.plan(nb_drones)
        history: list[str | Metrics] = []
        if path_by_plan is None:
            print("Can't find a path")
        else:
            simulation = Simulation(path_by_plan, config._connection)
            while any(not d._is_arrived for d in simulation._drones):
                moves = simulation.move_by_turn()
                if not moves:
                    raise ConfigError("One drone is bloqued")
                snapshot_hub, snapshot_link = Metrics.create_metric(
                    config._hubs, simulation._simul_connection, nb_drones)
                metric = Metrics(moves, snapshot_hub, snapshot_link)
                history.append(metric)
                if args.metrics:
                    metric.set_color(config._hubs)
                    metric.show()
                elif not args.visual:
                    print(" ".join(moves))
            if args.visual:
                visual = Visual(
                    config._hubs, simulation._simul_connection, history)
                visual.run()
            print(simulation._count_turn)
    except ConfigError as e:
        print(f"Error: {e}")
        sys.exit(1)
