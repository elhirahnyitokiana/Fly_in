#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   exception.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/20 11:15:07 by eralaima            #+#    #+#            #
#   Updated: 2026/10/22 11:34:28 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Create an specific error"""


class ConfigError(Exception):
    def __init__(self, message: str = "Unknown error") -> None:
        super().__init__(message)


"""Formate the error with number of line and the cause of error"""


def show_error(n_line: int, cause: str) -> None:
    raise ConfigError(f"line {n_line}: {cause}")
