from pydantic import BaseModel, Field, model_validator
from typing import Optional
from enum import Enum
import sys
import re
    
file_name = sys.argv[1]
NB_DRONE = 0

class Zone(str, Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

def main() -> dict:
    data = {}
    try:
        with open(file_name, "r") as f:
            content: list[str] = f.readlines()
        for n_line, line in enumerate(content):
            if not line or line[0] == "\n":
                continue
            if line.startswith("#"):
                continue
            if ":" not in line:
                raise Exception(f"Error - Line{n_line}: Missing ':'")
                break
            line = line.split(":")
            print(line)
            if line[0] == "nb_drones":
                try:
                    nb_drone: int = int(line[1].strip())
                    NB_DRONE = nb_drone
                    continue
                except ValueError as e:
                    raise ValueError(f"Error - Line{n_line}: {e}")
                    break
            if line[0] in ["start_hub", "end_hub", "hub"]:
                detail = line[1].strip()
                pattern = r'^([a-zA-Z0-9]+)\s+(\d+)\s+(\d+)\s+(.+)$'
                info = re.match(pattern, detail)
                data = {
                    'type': line[0],
                    'name': info.group(1),
                    'coordonne': (int(info.group(2)), int(info.group(3)))
                }
                if info.group(4):
                    metadata = dict(mt.split("=", 1) for mt in info.group(4).strip("[]").split())
                    data |= metadata
            print(data)
            # if "connection" in line[0]:
                
            # else:
            #     raise Exception("The first line need to be the number of drones")
            # if line[i] == ""
    except Exception as e:
        print(e)


class Hub(BaseModel):
    name: str
    coordonne: tuple
    color: Optional[str] = Field(default="none")
    zone: Zone = Field(default="normal")
    max_drones: int

# class Connection(BaseModel):



if __name__ == "__main__":
    main()
