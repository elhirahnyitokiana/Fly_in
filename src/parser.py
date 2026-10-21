from typing import Optional, Any
from enum import Enum
import sys
import re


LINE_HUB = re.compile(
    r'^(start_hub|end_hub|hub):\s([^-\s]+)'
    r'\s(-?\d+)\s(-?\d+)(?:\s\[([^\]]*)\])?$'
)
LINE_CONNECTION = r'^connection:\s([^-\s]+)-([^-\s]+)(?:\s\[([^\]]*)\])?$'
LINE_NB_DRONE = r'^nb_drones:\s(-?\d+)$'
METADATA_HUB = r'^(?:(?:color|max_drones|zone)=[^\]\s]+\s*)+$'
METADATA_CONNECTION = r'^max_link_capacity=\d+$'


"""Enumerate all type of zone"""
class Zone(str, Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

    def cost_estimate(type_zone: Zone) -> int:
        if type_zone == Zone.NORMAL:
            return 1
        elif type_zone == Zone.PRIORITY:
            return 0
        elif type_zone == Zone.RESTRICTED:
            return 2
        elif type_zone == Zone.BLOCKED:
            return None


"""
Define the hub class with name, coordonate, type of zone, metadata and list of neighbors
"""
class Hub:
    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Optional[str] = "normal",
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        self._name = name
        self._coordonate = coordonate
        self._color = color
        self._max_drone = max_drone
        self._zone = zone
        self._neighbor: list[Hub] = []

    def show(self) -> None:
        print("--- Informations du Hub ---")
        print(f"Nom : {self._name}")
        print(f"Coordonnées : {self._coordonate}")
        print(f"Neighbors: {self._neighbor}")
        print(f"Couleur : {getattr(self, '_color', 'N/A')}")
        print(f"Max Drones : {getattr(self, '_max_drone', 'N/A')}")
        print(f"Zone : {type(self._zone)}")


"""Define StartHub class like hub class with the same parameters"""
class StartHub(Hub):
    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Optional[str] = "normal",
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        super().__init__(name, coordonate, zone, max_drone, color)


"""Define EndHub class like hub class with the same parameters"""
class EndHub(Hub):
    def __init__(
        self,
        name: str,
        coordonate: tuple[int, int] = (0, 0),
        zone: Optional[str] = "normal",
        max_drone: Optional[int] = 1,
        color: Optional[str] = "None"
    ) -> None:
        super().__init__(name, coordonate, zone, max_drone, color)


"""Assigne zone to instance of connection and add each other in neighbor"""
class Connection:
    def __init__(
        self,
        list_connection: tuple[Hub, Hub],
        max_capacity: Optional[int] = 1
    ):
        self._zone_a = list_connection[0]
        self._zone_b = list_connection[1]
        self._max_capacity = max_capacity

    def add_to_neighbor(self) -> None:
        self._zone_a._neighbor.append(self._zone_b)
        self._zone_b._neighbor.append(self._zone_a)


"""Define drone class with id, the current hub and the destinated hub"""
class Drone:
    def __init__(
        self,
        _id: int,
        on: Hub,
        through: Optional[Connection] = None
    ):
        self._id = _id
        self._on = on
        self._through = through
        self._is_arrived = False


"""Create an specific error"""
class ConfigError(Exception):
    def __init__(self, message: str = "Unknown error") -> None:
        super().__init__(message)


"""Formate the error with number of line and the cause of error"""
def show_error(n_line: int, cause: str) -> None:
    raise ConfigError(f"line {n_line}: {cause}")


"""
Class of parsing: parse line by line 
"""
class ParseConfig():
    def __init__(self) -> None:
        self._nb_drone: int = 0
        self._start_hub: StartHub | None = None
        self._end_hub: EndHub | None = None
        self._connection: dict[tuple[str, str], Connection] = {}
        self._hubs: dict[str, Hub] = {}

    def parse_nb_drone(self, n_line: int, line: str) -> None:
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
                metadata = parse_config.parse_metadata(match.group(5))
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
                    # self._start_hub.show()
                    self._hubs[self._start_hub._name] = self._start_hub
                elif type_hub == "end_hub":
                    if self._end_hub:
                        show_error(n_line, "duplicates end_hub")
                    self._end_hub = EndHub(
                        name, coordonate, zone_obj, max_drone, color)
                    # self._end_hub.show()
                    self._hubs[self._end_hub._name] = self._end_hub
                else:
                    hub = Hub(name, coordonate, zone_obj, max_drone, color)
                    # hub.show()
                    self._hubs[hub._name] = hub
            else:
                show_error(n_line, "duplicates hub")
        else:
            show_error(n_line, "invalid format of hub line")
            return

    def parse_connection(self, n_line: int, line: str) -> None:
        match = re.match(LINE_CONNECTION, line)
        if match:
            name_zone_a = match.group(1)
            name_zone_b = match.group(2)
            try:
                zone_a_name, zone_b_name = set(
                    sorted([name_zone_a, name_zone_b], key=str.casefold))
            except ValueError:
                show_error(n_line, "the same connection must \
                not appear more than once")
            if zone_a_name not in self._hubs.keys():
                show_error(n_line, "unknown zone name")
            if zone_b_name not in self._hubs.keys():
                show_error(n_line, "unknown zone name")
            zone_a = self._hubs[zone_a_name]
            zone_b = self._hubs[zone_b_name]
            tuple_zone = (zone_a_name, zone_b_name)
            max_capacity: int = 1
            if match.group(3) and re.match(
                METADATA_CONNECTION, match.group(3)
            ):
                metadata = parse_config.parse_metadata(match.group(3))
                max_link = metadata.get("max_link_capacity")
                max_capacity = int(max_link)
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
        result = {}
        metadata = re.sub(r"[\]\[]", "", string)
        list_metadata = metadata.split()
        for m in list_metadata:
            result[m.split("=")[0].strip()] = m.split("=")[1].strip()
        return result

    def parse_fetch(self, n_line: int, line: str) -> None:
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
    # # try:
    #     with open(file_name, "r") as f:
    #         content: list[str] = f.readlines()
    #         if not content:
    #             raise Exception("empty file")
    #         if all(element.startswith("#") for element in content):
    #             raise Exception("empty file")
    #         if len(content) < 2:
    #             raise Exception("incomplete information")
    #         n_content = [
    #             element.strip()
    #             for element in content if not element.startswith("#")]
    #         if not n_content[0].startswith("nb_drones"):
    #             show_error(
    #                 1, "the first line must define the number of drones")
    #         for n_line, line in enumerate(content, 1):
    #             line = line.strip()
    #             parse_config.parse_fetch(n_line, line)
    #     if not parse_config._start_hub:
    #         raise Exception("Missing start_hub")
    #     if not parse_config._end_hub:
    #         raise Exception("Missing end_hub")
    # # except Exception as e:
    # #     print(f"Error: {e}")
    # #     sys.exit(1)

    with open(file_name, "r") as f:
        content: list[str] = f.readlines()
        if not content:
            raise Exception("empty file")
        if all(element.startswith("#") for element in content):
            raise Exception("empty file")
        if len(content) < 2:
            raise Exception("incomplete information")
        n_content = [
            element.strip()
            for element in content if not element.startswith("#")]
        if not n_content[0].startswith("nb_drones"):
            show_error(
                1, "the first line must define the number of drones")
        for n_line, line in enumerate(content, 1):
            line = line.strip()
            parse_config.parse_fetch(n_line, line)
        if not parse_config._start_hub:
            raise Exception("Missing start_hub")
        if not parse_config._end_hub:
            raise Exception("Missing end_hub")
