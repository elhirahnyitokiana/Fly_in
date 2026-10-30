import pygame
from simulation import Metrics
from element import Connection, StartHub
from math import ceil, floor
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
        lx = [h._coordonate[0] for h in hubs.values()]
        ly = [h._coordonate[1] for h in hubs.values()]
        min_x, max_x = min(lx), max(lx)
        if min_x == max_x:
            echelle_x = 1
        else:
            echelle_x = (width - 2 * marging) / (max_x - min_x)
        min_y, max_y = min(ly), max(ly)
        if min_y == max_y:
            echelle_y = 1
        else:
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
        if hasattr(coordonate, '_coordonate'):
            x, y = coordonate._coordonate
        else:
            x, y = coordonate
        px = marging + (x - min_x) * echelle_x
        py = marging + (y - min_y) * echelle_y
        return (int(px), int(py))

    @staticmethod
    def drone_states(
        historique: list[Metrics],
        position: dict[str, tuple[int, int]],
        start: str
    ) -> list[dict[str, tuple[int, int]]]:
        turns = [getattr(metric, "_moves", metric) for metric in historique]
        current = {
            move.split("-", 1)[0]: position[start]
            for turn in turns for move in turn
        }
        states: list[dict[str, tuple[int, int]]] = [current]
        for turn in turns:
            current = dict(current)
            for move in turn:
                drone, rest = move.split("-", 1)
                if rest in position:
                    current[drone] = position[rest]
                else:
                    a, b = rest.split("-", 1)
                    current[drone] = (
                        (position[a][0] + position[b][0]) // 2,
                        (position[a][1] + position[b][1]) // 2)
            states.append(current)
        return states

    def run(self) -> None:
        pygame.init()
        screen_w, screen_h = pygame.display.get_desktop_sizes()[0]
        width = min(1500, int(screen_w * 0.9))
        height = int(width * 800 / 1500)
        if height > screen_h * 0.85:
            height = int(screen_h * 0.85)
            width = int(height * 1500 / 800)
        scale = width / 1500
        marging = max(20, int(100 * scale))
        drone_size = max(12, int(63 * scale))
        frame = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Fly_in")
        # try:
        img = pygame.transform.scale(
            pygame.image.load('Background.png'), (width, height))
        img_2 = pygame.transform.scale(
            pygame.image.load('Background_2.png'), (width, height))
        img_hub = pygame.image.load('hub.png').convert_alpha()
        img_hub = pygame.transform.scale(
            img_hub, (max(20, int(138 * scale)), max(20, int(137 * scale))))
        img_drone = pygame.image.load('drone.png').convert_alpha()
        img_drone = pygame.transform.scale(
            img_drone, (drone_size, drone_size))
        font = pygame.font.Font(None, max(20, int(48 * scale)))
        min_x, min_y, echelle_x, echelle_y = Visual.convertion(
            self._hubs, width, height, marging)
        bg = (127, 127, 127)
        exit = False
        page = "home"
        pos: float = 0.0
        paused = False
        target: int | None = None
        last_change = pygame.time.get_ticks()
        rect = img.get_rect()
        position: dict[str, tuple[int, int]] = {}
        for name, hub in self._hubs.items():
            position[name] = Visual.to_pixel(
                hub, min_x, min_y, echelle_x, echelle_y, marging)
        states = Visual.drone_states(
            self._historique, position,
            next(n for n, h in self._hubs.items() if isinstance(h, StartHub)))
        scene = pygame.Surface((width, height)).convert()
        scene.blit(img_2, rect)
        for connection in self._connection:
            pygame.draw.line(scene, COLORS['white'], position[connection[0]],
                             position[connection[1]], max(1, int(4 * scale)))
        for name in self._hubs:
            rectangle = img_hub.get_rect()
            rectangle.center = position[name]
            scene.blit(img_hub, rectangle)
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
                            pos = 0.0
                elif page == "simulation" and event.type == pygame.KEYDOWN:
                    last = len(states) - 1
                    if event.key == pygame.K_RIGHT:
                        paused = True
                        target = min(
                            (target if target is not None and target > pos
                             else floor(pos)) + 1, last)
                    elif event.key == pygame.K_LEFT:
                        paused = True
                        target = max(
                            (target if target is not None and target < pos
                             else ceil(pos)) - 1, 0)
                    elif event.key == pygame.K_r:
                        pos = 0.0
                        target = None
                        paused = False
                        last_change = pygame.time.get_ticks()
            if page == "home":
                frame.blit(img, rect)
            elif page == "simulation":
                frame.blit(scene, rect)
                now = pygame.time.get_ticks()
                step = min((now - last_change) / 1000, 0.1)
                last_change = now
                if paused:
                    if target is not None:
                        speed = step / 0.3
                        if pos < target:
                            pos = min(pos + speed, target)
                        else:
                            pos = max(pos - speed, target)
                        if pos == target:
                            target = None
                else:
                    pos = min(pos + step, len(states) - 1)
                before = states[int(pos)]
                after = states[min(int(pos) + 1, len(states) - 1)]
                progress = pos - int(pos)
                for drone, (px, py) in after.items():
                    bx, by = before[drone]
                    x = int(bx + (px - bx) * progress)
                    y = int(by + (py - by) * progress)
                    rectangle = pygame.Rect(0, 0, drone_size, drone_size)
                    rectangle.center = (x, y)
                    frame.blit(img_drone, rectangle)
                label = font.render(f"{int(pos)} / {len(states) - 1}",
                                    True, (255, 255, 255))
                shadow = font.render(f"{int(pos)} / {len(states) - 1}",
                                     True, (0, 0, 0))
                corner = (marging // 2,
                          height - label.get_height() - marging // 2)
                frame.blit(shadow, (corner[0] + 2, corner[1] + 2))
                frame.blit(label, corner)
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

