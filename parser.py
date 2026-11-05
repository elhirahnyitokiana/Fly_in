#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/20 09:25:24 by eralaima            #+#    #+#            #
#   Updated: 2026/11/05 09:55:37 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Class of parsing: parse line by line"""

from typing import Any
import re
from .element import Hub, StartHub, EndHub, Zone, Connection, sort_connection
from .exception import ConfigError, show_error


LINE_HUB = re.compile(
    r'^(start_hub|end_hub|hub):\s([^-\s]+)'
    r'\s(-?\d+)\s(-?\d+)(?:\s\[([^\]]*)\])?$'
)
LINE_CONNECTION = r'^connection:\s([^-\s]+)-([^-\s]+)(?:\s\[([^\]]*)\])?$'
LINE_NB_DRONE = r'^nb_drones:\s(-?\d+)$'
METADATA_HUB = r'^(?:(?:color|max_drones|zone)=[^\]\s]+\s*)+$'
METADATA_CONNECTION = r'^max_link_capacity=\d+$'


class ParseConfig():
    """Define the ParseConfig.
    It parses each line by its type:
    hub, drone, connection, or metadata.
    """
    def __init__(self) -> None:
        """
        Create the ParserConfig; each line will be parsed.
        And all elements, like the number of drones, the start hub,
        the end hub, all connections,
        and all hubs will be stored as instances.
        """
        self._nb_drone: int = 0
        self._start_hub: StartHub | None = None
        self._end_hub: EndHub | None = None
        self._connection: dict[tuple[str, str], Connection] = {}
        self._hubs: dict[str, Hub] = {}

    def parse_nb_drone(self, n_line: int, line: str) -> None:
        """
        Return the number of drones from the `nb_drones` line
        (must be a positive int).
        """
        if self._nb_drone == 0:
            match = re.match(LINE_NB_DRONE, line)
            if match is None:
                show_error(n_line, "invalid number of drone line format")
                return
            x = int(match.group(1))
            if x <= 0:
                show_error(n_line, "number of drones must be positive")
            else:
                self._nb_drone = x
        else:
            show_error(n_line, "number of drones has already exist")

    def parse_hub(self, n_line: int, line: str) -> None:
        """
        Build a Hub from a hub line, with its metadata validated
        and defaults applied.
        """
        match = re.match(LINE_HUB, line)
        if match:
            type_hub = match.group(1)
            name = match.group(2)
            coordonate = (int(match.group(3)), int(match.group(4)))
            color = "None"
            max_drone = 1
            zone = Zone.NORMAL
            if match.group(5):
                if not re.match(METADATA_HUB, match.group(5)):
                    show_error(n_line, "invalid metadata")
                metadata = self.parse_metadata(match.group(5))
                zone = metadata.get("zone", "normal")
                color = metadata.get("color", "None")
                try:
                    zone_obj = Zone(zone)
                except ValueError:
                    show_error(n_line, "unknown type of zone")
                try:
                    max_drone = int(metadata.get("max_drones", 1))
                    if max_drone <= 0:
                        show_error(n_line, "max drones must be positive")
                except ValueError:
                    show_error(n_line, "max_drone must be integer")
            if name not in self._hubs.keys():
                if type_hub == "start_hub":
                    if self._start_hub:
                        show_error(n_line, "duplicates start_hub")
                    self._start_hub = StartHub(
                        name, coordonate, zone_obj, max_drone, color)
                    self._hubs[self._start_hub._name] = self._start_hub
                elif type_hub == "end_hub":
                    if self._end_hub:
                        show_error(n_line, "duplicates end_hub")
                    self._end_hub = EndHub(
                        name, coordonate, zone_obj, max_drone, color)
                    self._hubs[self._end_hub._name] = self._end_hub
                else:
                    hub = Hub(name, coordonate, zone_obj, max_drone, color)
                    self._hubs[hub._name] = hub
            else:
                show_error(n_line, "duplicates hub")
        else:
            show_error(n_line, "invalid format of hub line")
            return

    def parse_connection(self, n_line: int, line: str) -> None:
        """
        Build a Connection from a connection line,
        with its metadata validated and defaults applied.
        """
        match = re.match(LINE_CONNECTION, line)
        if match:
            name_zone_a = match.group(1)
            name_zone_b = match.group(2)
            try:
                zone_a_name, zone_b_name = set((name_zone_a, name_zone_b))
            except ValueError:
                show_error(n_line, "the same connection must \
                not appear more than once")
            if zone_a_name not in self._hubs.keys():
                show_error(n_line, "unknown zone name")
            if zone_b_name not in self._hubs.keys():
                show_error(n_line, "unknown zone name")
            zone_a = self._hubs[zone_a_name]
            zone_b = self._hubs[zone_b_name]
            tuple_zone = sort_connection(zone_a_name, zone_b_name)
            max_capacity: int = 1
            if match.group(3) and re.match(
                METADATA_CONNECTION, match.group(3)
            ):
                metadata = self.parse_metadata(match.group(3))
                max_link = metadata.get("max_link_capacity")
                max_capacity = int(max_link) if max_link is not None else 0
                if max_capacity <= 0:
                    show_error(n_line, "max link capacity must be positive")
            connect = Connection((zone_a, zone_b), max_capacity)
            if tuple_zone in self._connection.keys():
                show_error(n_line, "duplicate connection")
            self._connection[tuple_zone] = connect
            connect.add_to_neighbor()
        else:
            show_error(n_line, "invalid format connection line")
            return

    def parse_metadata(self, string: str) -> dict[str, Any]:
        """
        Parse the bracket metadata of a line into a validated dict
        (unknown keys refused).
        """
        result = {}
        metadata = re.sub(r"[\]\[]", "", string)
        list_metadata = metadata.split()
        for m in list_metadata:
            result[m.split("=")[0].strip()] = m.split("=")[1].strip()
        return result

    def parse_fetch(self, n_line: int, line: str) -> None:
        """
        Match each line against the regexes to find its type
        (nb_drones, hub, connection, metadata)
        and send it to the right parse function.
        """
        if line.startswith("nb_drones"):
            self.parse_nb_drone(n_line, line)
        elif line.startswith(("start_hub", "end_hub", "hub")):
            self.parse_hub(n_line, line)
        elif line.startswith("connection"):
            self.parse_connection(n_line, line)
        elif not line:
            return
        elif line.startswith("#"):
            return
        else:
            show_error(n_line, "unknown line")


def parse_file(file_name: str) -> ParseConfig:
    """Parse the whole map file and return the entire object ParseConfig."""
    parse_config = ParseConfig()
    try:
        with open(file_name, "r") as f:
            content: list[str] = f.readlines()
            if not content:
                raise ConfigError("empty file")
            if all(element.startswith("#") for element in content):
                raise ConfigError("empty file")
            if len(content) < 2:
                raise ConfigError("incomplete information")
            n_content = [
                element.strip()
                for element in content if element.strip() and
                not element.startswith("#")]
            if not n_content[0].startswith("nb_drones"):
                show_error(
                    1, "the first line must define the number of drones")
            for n_line, line in enumerate(content, 1):
                line = line.strip()
                parse_config.parse_fetch(n_line, line)
        if not parse_config._start_hub:
            raise ConfigError("Missing start_hub")
        if not parse_config._end_hub:
            raise ConfigError("Missing end_hub")
        for hub in parse_config._hubs.values():
            hub.set_cost_zone()
            hub.set_neighbor_accessible()
        return parse_config
    except Exception as e:
        raise ConfigError(f"{e}")
