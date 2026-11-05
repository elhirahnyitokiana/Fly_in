#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   exception.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/20 11:15:07 by eralaima            #+#    #+#            #
#   Updated: 2026/11/05 09:31:01 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""
ConfigError is raised when the map file is invalid
(bad line, unknown zone, duplicate, missing start/end hub).
"""


class ConfigError(Exception):
    """Create an specific error"""

    def __init__(self, message: str = "Unknown error") -> None:
        """Store the error message shown when the map file is invalid."""
        super().__init__(message)


def show_error(n_line: int, cause: str) -> None:
    """Formate the error with number of line and the cause of error"""
    raise ConfigError(f"line {n_line}: {cause}")
