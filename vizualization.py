import pygame
from pygame.locals import *
from simulation import Metrics
from element import Connection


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
        colors = {
                    "blue": (5, 210, 248, 0.8),
                    "yellow": (248, 215, 5, 0.8),
                    "red": (252, 57, 88, 0.8),
                    "orange": (230, 127, 12, 0.8),
                    "purple": (157, 34, 249, 0.8),
                    "white": (255, 255, 255, 0.8),
                }

    def run(self):
        pygame.init()
        frame = pygame.display.set_mode((1500, 800))
        pygame.display.set_caption("Fly_in")
        img = pygame.image.load('Background.png')
        bg = (127, 127, 127)
        exit = False
        while not exit:
            for event in pygame.event.get():
                frame.fill(bg)
                rect = img.get_rect()
                if event.type == pygame.QUIT:
                    exit = True
                frame.blit(img, rect)
            pygame.display.update()


# if __name__ == "__main__":
#     visual = Visual({}, {}, [])
#     visual.run()
