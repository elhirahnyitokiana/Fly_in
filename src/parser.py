from typing import Optional
from enum import Enum
import sys
import re


LINE_HUB = r'^(start_hub|end_hub|hub):\s([^-\s]+)\s(-?\d+)\s(-?\d+)(?:\s\[([^\]]*)\])?$'
LINE_CONNECTION = r'^connection:\s([^-\s]+)-([^-\s]+)(?:\s\[([^\]]*)\])?$'
LINE_NB_DRONE = r'^nb_drones:\s(-?\d+)$'

class Zone(str, Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Hub():
    def __init__(
        self,
        name: str,
        coordonate: tuple = (0, 0),
        zone: Optional[str] = "normal",
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
        ) -> None:
        self._name = name
        self._coordonate = coordonate
        self._color = color
        self._max_drone = max_drone
        self._zone = zone
        self._neighbor: list = []
    
    
    def show(self) -> None:
        print("--- Informations du Hub ---")
        print(f"Nom : {self._name}")
        print(f"Coordonnées : {self._coordonate}")
        print(f"Neighbors: {self._neighbor}")
        print(f"Couleur : {getattr(self, '_color', 'N/A')}")
        print(f"Max Drones : {getattr(self, '_max_drone', 'N/A')}")
        print(f"Zone : {getattr(self, '_zone', 'N/A')}")


class StartHub(Hub):
    def __init__(
        self,
        name: str,
        coordonate: tuple = (0, 0),
        zone: Optional[str] = "normal",
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
        ) -> None:
        super().__init__(name, coordonate, zone, max_drone, color)
        self._neighbor: list = []



class EndHub(Hub):
    def __init__(
        self,
        name: str,
        coordonate: tuple = (0, 0),
        zone: Optional[str] = "normal",
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
        ) -> None:
        super().__init__(name, coordonate, zone, max_drone, color)
        self._neighbor: list = []


class Connection:
    def __init__(
        self,
        list_connection: list[Hub, Hub],
        max_capacity: Optional[int] = 1
        ):
        self._zone_a = list_connection[0]
        self._zone_b = list_connection[1]
        self._max_capacity = max_capacity


    def add_to_neighbor(self):
        self._zone_a._neighbor.append(self._zone_b)
        self._zone_b._neighbor.append(self._zone_a)
        print(self._zone_a._name, self._zone_a._neighbor)
        print(self._zone_b._name, self._zone_b._neighbor)


class ConfigError(Exception):
    def __init__(self, message: str = "Unknown error") -> None:
        super().__init__(message)


def show_error(n_line: int, cause: str) -> None:
    raise ConfigError(f"line {n_line}: {cause}")


class ParseConfig():
    def __init__(self) -> None:
        self._nb_drone: int
        self._list_hubs: list = []
        self._hubs: dict = {}

    
    def parse_nb_drone(self, n_line: int, line: str):
        if n_line != 1:
            show_error(n_line, "the first line must define the number of drones")
            return
        match = re.match(LINE_NB_DRONE, line)
        if not match:
            show_error(n_line, "invalid number of drone line format")
        x = int(match.group(1))
        if x <= 0:
            show_error(n_line, "number of drones must be positive")
        else:
            self._nb_drone = x


    def parse_hub(self, n_line: int, line: str):
        if re.match(LINE_HUB, line):
            match = re.match(LINE_HUB, line)
            type_hub = match.group(1)
            name = match.group(2)
            coordonate = (int(match.group(3)), int(match.group(4)))
            if match.group(5):
                metadata = parse_config.parse_metadata(match.group(5))
                color = metadata.get("color", "None")
                max_drone = metadata.get("max_drones", 1)
                zone = metadata.get("zone", "normal")
            match type_hub:
                case "start_hub":
                    hub = StartHub(name, coordonate, zone, max_drone, color)
                    if not hub._name in self._hubs.keys():
                        self._hubs[hub._name] = hub
                    else:
                        show_error(n_line, "duplicates hub")
                    # hub.show()
                case "end_hub":
                    hub = EndHub(name, coordonate, zone, max_drone, color)
                    if not hub._name in self._hubs.keys():
                        self._hubs[hub._name] = hub
                    else:
                        show_error(n_line, "duplicates hub")
                    # hub.show()
                case "hub":
                    hub = Hub(name, coordonate, zone, max_drone, color)
                    if not hub._name in self._hubs.keys():
                        self._hubs[hub._name] = hub
                    else:
                        show_error(n_line, "duplicates hub")
                    # hub.show()
        else:
            show_error(n_line, "invalid format of hub line")


    def parse_connection(self, n_line: int, line: str):
        if re.match(LINE_CONNECTION, line):
            match = re.match(LINE_CONNECTION, line)
            zone_a_name = match.group(1)
            zone_b_name = match.group(2)
            if zone_a_name == zone_b_name:
                show_error(n_line, "the same connection must not appear more than once")
            if not zone_a_name in self._hubs.keys():
                show_error(n_line, "unknown zone name")
            if not zone_b_name in self._hubs.keys():
                show_error(n_line, "unknown zone name")
            zone_a = self._hubs[zone_a_name]
            zone_b = self._hubs[zone_b_name]
            max_capacity = 1
            if match.group(3):
                metadata = parse_config.parse_metadata(match.group(3))
                max_capacity = metadata.get("max_link_capacity")
            connect = Connection([zone_a, zone_b], max_capacity)
            connect.add_to_neighbor()
        else:
            show_error(n_line, "invalid format connection line")


    def parse_metadata(self, string: str) -> dict:
        result = {}
        metadata = re.sub(r"[\]\[]", "", string)
        list_metadata = metadata.split()
        for m in list_metadata:
            result[m.split("=")[0].strip()] = m.split("=")[1].strip()
        return result


    def parse_fetch(self, n_line: int, line: str):
        if line.startswith("nb_drones"):
            parse_config.parse_nb_drone(n_line, line)
        elif line.startswith(("start_hub", "end_hub", "hub")):
            parse_config.parse_hub(n_line, line)
        elif line.startswith("connection"):
            parse_config.parse_connection(n_line, line)
        elif not line:
            return
        elif line.startswith("#"):
            return
        else:
            show_error(n_line, "unknown line")


if __name__ == "__main__":
    file_name = sys.argv[1]
    parse_config = ParseConfig()
    try:
        with open(file_name, "r") as f:
            content: list[str] = f.readlines()
            if len(content) < 2:
                raise Exception("incomplete information")
            if not content:
                raise Exception("empty file")
            if all(element.startswith("#") for element in content):
                raise Exception("empty file")
            for n_line, line in enumerate(content, 1):
                line = line.strip()
                parse_config.parse_fetch(n_line, line)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
