import pygame
from simulation import Metrics
from element import Connection
import sys
from datetime import datetime

COLORS = {
            "blue": (5, 210, 248, 0.8),
            "yellow": (248, 215, 5, 0.8),
            "red": (252, 57, 88, 0.8),
            "orange": (230, 127, 12, 0.8),
            "purple": (157, 34, 249, 0.8),
            "white": (255, 255, 255, 0.8),
        }

class Visual:
    def __init__(
        self,
        hubs: dict[str, tuple[int, int]],
        connection: dict[tuple[str, str], Connection],
        historique: list[Metrics]
    ) -> None:
        self._hubs = hubs
        self._connection = connection
        self._historique = historique

    @staticmethod
    def convertion(hubs, width, height, marging):
        lx = [x for x, y in hubs.values()]
        ly = [y for x, y in hubs.values()]
        min_x, max_x = min(lx), max(lx)
        if min_x == max_x:
            raise Exception("Can't draw a visual")
        min_y, max_y = min(ly), max(ly)
        echelle_x = (width - 2 * marging) / (max_x - min_x)
        echelle_y = (height - 2 * marging) / (max_y - min_y)
        return int(min_x), int(min_y), int(echelle_x), int(echelle_y)

    @staticmethod
    def to_pixel(
        coordonate,
        min_x, min_y,
        echelle_x,
        echelle_y,
        marging
    ) -> tuple[int, int]:
        px = marging + (coordonate[0] - min_x) * echelle_x
        py = marging + (coordonate[1] - min_y) * echelle_y
        return (int(px), int(py))

    @staticmethod
    def on_hub(
        historique: list[Metrics],
        turn: int,
        start: str,
        nb_drones: int
    ) -> dict[str, str]:
        position = {}
        for i in range(1, nb_drones + 1):
            position[f"D{i}"] = start
        for t in range(0, turn + 1):
            moves = historique[t]
            for move in moves:
                drone, hub = move.split('-')
                position[drone] = hub
        return position

    def run(self) -> None:
        pygame.init()
        frame = pygame.display.set_mode((1500, 800))
        pygame.display.set_caption("Fly_in")
        # try:
        img = pygame.image.load('Background.png')
        img_2 = pygame.image.load('Background_2.png')
        img_hub = pygame.image.load('hub.png').convert_alpha()
        img_hub = pygame.transform.scale(img_hub, (138, 137))
        img_drone = pygame.image.load('drone.png').convert_alpha()
        img_drone = pygame.transform.scale(img_drone, (63, 63))
        min_x, min_y, echelle_x, echelle_y = Visual.convertion(
            self._hubs, 1500, 800, 100)
        bg = (127, 127, 127)
        exit = False
        page = "home"
        rect = img.get_rect()
        position: dict[str, tuple[int, int]] = {}
        moves: dict[str, str] = {}
        hub_reserved: list[str] = []
        for name, hub in self._hubs.items():
            position[name] = Visual.to_pixel(hub, min_x, min_y, echelle_x, echelle_y, 100)
        while not exit:
            for event in pygame.event.get():
                frame.fill(bg)
                if event.type == pygame.QUIT:
                    exit = True
                if page == "home":
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_RETURN:
                            page = "simulation"
                            last_change = pygame.time.get_ticks()
                            turn: int = 0
            if page == "home":
                frame.blit(img, rect)
            elif page == "simulation":
                frame.blit(img_2, rect)
                now = pygame.time.get_ticks()
                nb_turn = len(self._historique)
                for connection in self._connection:
                    start = position[connection[0]]
                    end = position[connection[1]]
                    pygame.draw.line(frame, COLORS['white'], start, end, 4)
                for name, hub in self._hubs.items():
                    (px, py) = position[name]
                    rectangle = pygame.Rect(0, 0, 138, 137)
                    rectangle.center = (px, py)
                    frame.blit(img_hub, rectangle)
                if (now - last_change) >= 1000 and turn < nb_turn - 1:
                    turn += 1
                    last_change = now
                    moves = Visual.on_hub(self._historique, turn, start, 2)
                    hub_reserved: list[str] = list(set(moves.values()))
                for name in hub_reserved:
                    (px, py) = position[name]
                    recta = pygame.Rect(0, 0, 63, 63)
                    recta.center = (px, py)
                    frame.blit(img_drone, recta)
            pygame.display.update()
        # except Exception as e:
        #     print(f"Error: {e}")
        #     sys.exit()



if __name__ == "__main__":
    hubs = {
        "hub": (0, 0),
        "mid": (4, 3),
        "tunnel": (7, 1),
        "goal": (10, 4)
    }
    connection = {
        ("hub", "mid"): None,
        ("mid", "tunnel"): None,
        ("goal", "tunnel"): None
    }
    historique = [
        ["D1-mid"],
        ["D1-tunnel", "D2-mid"],
        ["D1-goal", "D2-tunnel"],
        ["D2-goal"],
    ]
    visual = Visual(hubs, connection, historique)
    visual.run()

