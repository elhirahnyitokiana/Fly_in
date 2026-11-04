import pygame
from simulation import Metrics
from element import Connection, StartHub
import sys
from datetime import datetime

COLORS = {
            'blue': 'planet_blue.png',
            'orange': 'planet_orange.png',
            'yellow': 'planet_yellow.png',
            'red': 'planet_red.png',
            'green': 'planet_green.png',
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
        lx = [hub._coordonate[0] for hub in hubs.values()]
        ly = [hub._coordonate[1] for hub in hubs.values()]
        min_x, max_x = min(lx), max(lx)
        min_y, max_y = min(ly), max(ly)
        if min_x == max_x:
            echelle_x = 1
        else:
            echelle_x = (width - 2 * marging) / (max_x - min_x)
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
    def drone(historique: list[Metrics], position: dict[str, tuple[int, int]], start: str) -> list[int]:
        turns = [getattr(metric, "_moves", metric) for metric in historique]
        current = {move.split("-", 1)[0]: start for turn in turns for move in turn}
        states: list[dict[str, tuple[int, int]]] = [current]
        for turn in turns:
            current = dict(current)
            for move in turn:
                drone, reste = move.split("-", 1)
                if reste in position:
                    current[drone] = position[reste]
                else:
                    a, b = reste.split("-", 1)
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
        img = pygame.transform.smoothscale(pygame.image.load('Background.png').convert(), (width, height))
        img_2 = pygame.transform.smoothscale(pygame.image.load('Background_2.png').convert(), (width, height))

        img_hub = pygame.image.load('hub.png').convert_alpha()
        img_hub = pygame.transform.scale_by(
            img_hub, (max(20, int(88 * scale)) / max(img_hub.get_size())))
        img_drone = pygame.image.load('drone.png').convert_alpha()
        img_drone = pygame.transform.scale(img_drone, (drone_size, drone_size))
        font = pygame.font.Font(None, max(20, int(88 * scale)))
        min_x, min_y, echelle_x, echelle_y = Visual.convertion(
            self._hubs, width, height, marging)
        clock = pygame.time.Clock()
        bg = (127, 127, 127)
        exit = False
        page = "home"
        rect = img.get_rect()
        turn: int = 0
        position: dict[str, tuple[int, int]] = {}
        label_hub = {}
        for name, hub in self._hubs.items():
            position[name] = Visual.to_pixel(hub, min_x, min_y, echelle_x, echelle_y, marging)
            label_hub[name] = font.render(name, True, (255, 255, 255))
        states = Visual.drone(self._historique, position, position[next(
            n for n, h in self._hubs.items() if isinstance(h, StartHub))])
        image_hub = {}
        for color in COLORS:
            pic = pygame.image.load(COLORS[color])
            pic = pygame.transform.scale(pic, (max(20, int(88 * scale)), max(img_hub.get_size())))
            image_hub[color] = pic
        while not exit:
            clock.tick(60)
            for event in pygame.event.get():
                frame.fill(bg)
                if event.type == pygame.QUIT:
                    exit = True
                if page == "home":
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_RETURN:
                            page = "simulation"
                            last_frame = pygame.time.get_ticks()
                            pos: float = 0.0
                        if event.key == pygame.K_q:
                            exit = True
            if page == "home":
                frame.blit(img, rect)
            elif page == "simulation":
                frame.blit(img_2, rect)
                now = pygame.time.get_ticks()
                step = (now - last_frame) / 1000
                last_frame = now
                pos = min(pos + step, len(states) - 1)
                i: int = int(pos)
                progress = pos - i
                for connection in self._connection:
                    start = position[connection[0]]
                    end = position[connection[1]]
                    pygame.draw.line(frame, "white", start, end, 4)
                for name, hub in self._hubs.items():
                    pic_hub = image_hub.get(hub._color, img_hub)
                    (px, py) = position[name]
                    rectangle = pic_hub.get_rect()
                    frame.blit(pic_hub, pic_hub.get_rect(center=(px, py)))
                    rect_txt = label_hub[name].get_rect()
                    rect_txt.midbottom = (rectangle.centerx, rectangle.top - marging)
                    frame.blit(label_hub[name], rect_txt)            
                now = pygame.time.get_ticks()
                nb_turn = len(self._historique)
                before = states[i]
                after = states[min(i + 1, len(states) - 1)]
                for drone, (px, py) in after.items():
                    bx, by = before[drone]
                    x = bx + (px - bx) * progress
                    y = by + (py - by) * progress
                    recta = pygame.Rect(0, 0, drone_size, drone_size)
                    recta.center = (int(x), int(y))
                    frame.blit(img_drone, recta)
            pygame.display.update()
        # except Exception as e:
        #     print(f"Error: {e}")
        #     sys.exit()

