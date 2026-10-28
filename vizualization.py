import pygame
from pygame.locals import *

def main():
    pygame.init()

    frame = pygame.display.set_mode((1500, 800))
    pygame.display.set_caption("Fly_in")
    img = pygame.image.load('assets/Background.png')
    bg = (127, 127, 127)
    exit = False
    colors = {
                "blue": (5, 210, 248, 0.8),
                "yellow": (248, 215, 5, 0.8),
                "red": (252, 57, 88, 0.8),
                "orange": (230, 127, 12, 0.8),
                "purple": (157, 34, 249, 0.8),
                "white": (255, 255, 255, 0.8),
            }
    while not exit:
        for event in pygame.event.get():
            frame.fill(bg)
            rect = img.get_rect()
            if event.type == pygame.QUIT:
                exit = True
            frame.blit(img, rect)
        pygame.display.update()


if __name__ == "__main__":
    main()