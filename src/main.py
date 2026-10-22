#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 09:25:20 by eralaima            #+#    #+#            #
#   Updated: 2026/10/22 11:06:11 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from .parser import parse_file
from .path_finder import PathFinder
from .exception import ConfigError
import sys

if __name__ == "__main__":
    file_name = sys.argv[1]
    try:
        config = parse_file(file_name)
        find_path = PathFinder(config._hubs)
        if config._start_hub is not None and config._end_hub is not None:
            path = find_path.shortest_path(config._start_hub, config._end_hub)
        if path is None:
            print("Can't find a path")
        else:
            print([p._name for p in path])
    except ConfigError as e:
        print(f"Error: {e}")
        sys.exit(1)
