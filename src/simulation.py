#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 11:33:46 by eralaima            #+#    #+#            #
#   Updated: 2026/10/22 11:37:13 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

class Simulation:
    def __init__(self) -> None:
        self._drones = []
        self._count_turn: int = 0
        self._exit