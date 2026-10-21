from typing import Optional
from enum import Enum
import sys
import re


LINE_HUB = r'^(start_hub|end_hub|hub):\s([^-\s]+)\s(-?\d+)\s(-?\d+)(?:\s\[([^\]]*)\])?$'
LINE_CONNECTION = r'^connection:\s([^-\s]+)-([^-\s]+)(?:\s\[([^\]]*)\])?$'
LINE_NB_DRONE = r'^nb_drones:\s(-?\d+)$'
METADATA_HUB = r'^(?:(?:color|max_drones|zone)=[^\]\s]+\s*)+$'
METADATA_CONNECTION = r'^max_link_capacity=\d+$'


class Zone(str, Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Hub:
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


class Drone:
    def __init__(self, _id: int, on: Hub, through: Optional[Connection] = None):
        self._id = _id
        self._on = on
        self._through = through
        self._is_arrived = False


class ConfigError(Exception):
    def __init__(self, message: str = "Unknown error") -> None:
        super().__init__(message)


def show_error(n_line: int, cause: str) -> None:
    raise ConfigError(f"line {n_line}: {cause}")


class ParseConfig():
    def __init__(self) -> None:
        self._nb_drone: int = 0
        self._start_hub: StartHub = None
        self._end_hub: EndHub = None
        self._hubs: dict = {}

    
    def parse_nb_drone(self, n_line: int, line: str):
        if self._nb_drone == 0:
            match = re.match(LINE_NB_DRONE, line)
            if not match:
                show_error(n_line, "invalid number of drone line format")
            x = int(match.group(1))
            if x <= 0:
                show_error(n_line, "number of drones must be positive")
            else:
                self._nb_drone = x
        else:
            show_error(n_line, "number of drones has already exist")


    def parse_hub(self, n_line: int, line: str):
        if re.match(LINE_HUB, line):
            match = re.match(LINE_HUB, line)
            type_hub = match.group(1)
            name = match.group(2)
            coordonate = (int(match.group(3)), int(match.group(4)))
            color = "None"
            max_drone = 1
            zone = Zone.NORMAL
            all_zone = [element.value for element in Zone]
            if match.group(5):
                if not re.match(METADATA_HUB, match.group(5)):
                    show_error(n_line, "invalid metadata")
                metadata = parse_config.parse_metadata(match.group(5))
                zone = metadata.get("zone", "normal")
                color = metadata.get("color", "None")
                try:
                    Zone(zone)
                except ValueError:
                    show_error(n_line, "unknown type of zone")
                try:
                    max_drone = int(metadata.get("max_drones", 1))
                    if max_drone <= 0:
                        show_error(n_line, "max drones must be positive")
                except ValueError:
                    show_error(n_line, "max_drone must be integer")

            hub_classes = {
                "start_hub": StartHub,
                "end_hub": EndHub,
                "hub": Hub
            }
            hub = hub_classes[type_hub](name, coordonate, zone, max_drone, color)
            if not name in self._hubs.keys():
                if type_hub == "start_hub":
                    if self._start_hub:
                        show_error(n_line, "duplicates start_hub")
                    self._start_hub = hub
                elif type_hub == "end_hub":
                    if self._end_hub:
                        show_error(n_line, "duplicates end_hub")
                    self._end_hub = hub
                self._hubs[hub._name] = hub
            else:
                show_error(n_line, "duplicates hub")
        else:
            show_error(n_line, "invalid format of hub line")


    def parse_connection(self, n_line: int, line: str):
        if re.match(LINE_CONNECTION, line):
            match = re.match(LINE_CONNECTION, line)
            name_zone_a = match.group(1)
            name_zone_b = match.group(2)
            try:
                zone_a_name, zone_b_name = set(sorted([name_zone_a, name_zone_b]))
            except ValueError:
                show_error(n_line, "the same connection must not appear more than once")
            if not zone_a_name in self._hubs.keys():
                show_error(n_line, "unknown zone name")
            if not zone_b_name in self._hubs.keys():
                show_error(n_line, "unknown zone name")
            zone_a = self._hubs[zone_a_name]
            zone_b = self._hubs[zone_b_name]
            max_capacity = 1
            if match.group(3) and re.match(METADATA_CONNECTION, match.group(3)):
                metadata = parse_config.parse_metadata(match.group(3))
                max_capacity = int(metadata.get("max_link_capacity"))
                if max_capacity <= 0:
                    show_error(n_line, "max link capacity must be positive")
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
            if not content:
                raise Exception("empty file")
            if all(element.startswith("#") for element in content):
                raise Exception("empty file")
            if len(content) < 2:
                raise Exception("incomplete information")
            n_content = [element.strip() for element in content if not element.startswith("#")]
            if not n_content[0].startswith("nb_drones"):
                show_error(1, "the first line must define the number of drones")
            for n_line, line in enumerate(content, 1):
                line = line.strip()
                parse_config.parse_fetch(n_line, line)
        if not parse_config._start_hub:
            raise Exception("Missing start_hub")
        if not parse_config._end_hub:
            raise Exception("Missing end_hub")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


    # with open(file_name, "r") as f:
    #     content: list[str] = f.readlines()
    #     if len(content) < 2:
    #         raise Exception("incomplete information")
    #     if not content:
    #         raise Exception("empty file")
    #     if all(element.startswith("#") for element in content):
    #         raise Exception("empty file")
    #     n_content = [element for element in content if not element.startswith("#")]
    #     if not n_content[0].startswith("nb_drones"):
    #         show_error(1, "the first line must define the number of drones")
    #     for n_line, line in enumerate(content, 1):
    #         line = line.strip()
    #         parse_config.parse_fetch(n_line, line)
