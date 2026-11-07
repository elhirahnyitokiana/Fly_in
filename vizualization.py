#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   vizualization.py                                     :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: eralaima <eralaima@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/26 08:31:00 by  eralaima           #+#    #+#            #
#   Updated: 2026/11/07 11:09:54 by eralaima           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Pygame visualization, opened with --visual flag."""

import pygame
from element import Connection, StartHub, Hub
import sys
from math import floor, ceil
from simulation import Metrics
from typing import Any

COLORS = {
            'blue': 'planet_blue.png',
            'orange': 'planet_orange.png',
            'yellow': 'planet_yellow.png',
            'red': 'planet_red.png',
            'green': 'planet_green.png'
        }


class Visual:
    """
    Define the Visual;
    displays the recorded turns as an animation
    of the drones moving on the map.
    """
    def __init__(
        self,
        hubs: dict[str, Hub],
        connection: dict[tuple[str, str], Connection],
        history: list[str | Metrics]
    ) -> None:
        """
        Create the Visual as an object,
        it needs all information about hubs,
        connections, and history (all moves described by Metrics).
        """
        self._hubs = hubs
        self._connection = connection
        self._history = history

    @staticmethod
    def convertion(
        hubs: dict[str, Hub],
        width: float,
        height: float,
        marging: float
    ) -> tuple[int, int, int, int]:
        """
        Compute the scale and offset from the map bounds
        (min and max of the coordinates) and the window size,
        so the whole map fits on screen.
        """
        lx = [hub._coordonate[0] for hub in hubs.values()]
        ly = [hub._coordonate[1] for hub in hubs.values()]
        min_x, max_x = min(lx), max(lx)
        min_y, max_y = min(ly), max(ly)
        echelle_x: float = 0.0
        echelle_y: float = 0.0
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
        coordonate: Any,
        min_x: int, min_y: int,
        echelle_x: int,
        echelle_y: int,
        marging: float
    ) -> tuple[int, int]:
        """Apply the scale and offset to one map coordinate
        and return its pixel position on the window."""
        if hasattr(coordonate, '_coordonate'):
            x, y = coordonate._coordonate
        else:
            x, y = coordonate
        px = marging + (x - min_x) * echelle_x
        py = marging + (y - min_y) * echelle_y
        return (int(px), int(py))

    @staticmethod
    def drone(
        history: list[str | Metrics],
        position: dict[str, tuple[int, int]],
        start: tuple[int, int]
    ) -> list[dict[str, tuple[int, int]]]:
        """
        Return the state of every drone at each turn,
        precomputed from the history.
        """
        turns: list[Any | list[str] | str] = [metric._moves if hasattr(
            metric, "_moves") else metric for metric in history]
        current: dict[str, tuple[int, int]] = {
            move.split("-", 1)[0]: start for turn in turns for move in turn}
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
        """
        The turn history recorded by the simulation (moves and metrics) is
        read to precompute the state of each drone at every turn.
        The position of each drone is interpolated over time, so it glides from
        one zone to the next instead of jumping.
        The static scene (night sky background, zones and connections) is drawn
        once and reused at every frame,
        with the drones and metrics drawn on top.
        The turns advance on their own (auto play) after pressing Enter.
        The arrow keys change the page or turn, and R restarts the animation.
        """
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
        try:
            img = pygame.transform.smoothscale(
                pygame.image.load('Background.png').convert(), (width, height))
            img_2 = pygame.transform.smoothscale(
                pygame.image.load(
                    'Background_2.png').convert(), (width, height))
            img_hub = pygame.image.load('hub.png').convert_alpha()
            img_hub = pygame.transform.scale_by(
                img_hub, (max(20, int(88 * scale)) / max(img_hub.get_size())))
            img_drone = pygame.image.load('drone.png').convert_alpha()
            img_drone = pygame.transform.scale(
                img_drone, (drone_size, drone_size))
            min_x, min_y, echelle_x, echelle_y = Visual.convertion(
                self._hubs, width, height, marging)
            clock = pygame.time.Clock()
            bg = (127, 127, 127)
            exit = False
            page = "home"
            rect = img.get_rect()
            target: int | None = None
            paused: bool = False
            position: dict[str, tuple[int, int]] = {}
            font = pygame.font.Font(
                "Audiowide-Regular.ttf", max(5, int(10 * scale)))
            font_drone = pygame.font.Font(
                None, max(20, int(10 * scale)))
            font_counter = pygame.font.Font(
                "RubikMaze-Regular.ttf", max(10, int(40 * scale)))
            label_hub: dict[str, pygame.Surface] = {}
            label_drone: dict[str, pygame.Surface] = {}
            label_turn: list[pygame.Surface] = []
            image_hub: dict[str, pygame.Surface] = {}
            for name, hub in self._hubs.items():
                position[name] = Visual.to_pixel(
                    hub, min_x, min_y, echelle_x, echelle_y, marging)
                label_hub[name] = font.render(
                    name.capitalize(), True, (204, 204, 232))
            states = Visual.drone(self._history, position, position[next(
                n for n, h in self._hubs.items() if isinstance(h, StartHub))])
            total_turn = len(states) - 1
            for drone in states[0]:
                label_drone[drone] = font_drone.render(
                    drone, True, (255, 222, 89))
            label_turn = [font_counter.render(
                f"{k} / {total_turn}", True, (
                    255, 255, 255)) for k in range(len(states))]
            for color in COLORS:
                pic = pygame.image.load(COLORS[color])
                pic = pygame.transform.scale(
                    pic, (max(20, int(88 * scale)), max(img_hub.get_size())))
                image_hub[color] = pic
            while not exit:
                clock.tick(60)
                for event in pygame.event.get():
                    frame.fill(bg)
                    if event.type == pygame.QUIT:
                        exit = True
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_q:
                            exit = True
                    if page == "home":
                        if event.type == pygame.KEYDOWN:
                            if event.key == pygame.K_RETURN:
                                page = "simulation"
                                last_frame = pygame.time.get_ticks()
                                pos: float = 0.0
                    else:
                        prec = len(states) - 1
                        if event.type == pygame.KEYDOWN:
                            if event.key == pygame.K_SPACE:
                                paused = not paused
                            if event.key == pygame.K_RIGHT:
                                paused = True
                                target = min(
                                    (target if target is not None
                                     and target > pos
                                     else floor(pos)) + 1, prec)
                            elif event.key == pygame.K_LEFT:
                                paused = True
                                target = max(
                                    (target if target is not None
                                     and target < pos
                                     else ceil(pos)) - 1, 0)
                            elif event.key == pygame.K_r:
                                pos = 0.0
                                target = None
                                paused = False
                if page == "home":
                    frame.blit(img, rect)
                elif page == "simulation":
                    frame.blit(img_2, rect)
                    now = pygame.time.get_ticks()
                    step = (now - last_frame) / 1000
                    last_frame = now
                    i: int = int(pos)
                    progress = pos - i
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
                    for connection in self._connection:
                        start = position[connection[0]]
                        end = position[connection[1]]
                        pygame.draw.line(frame, (96, 96, 140), start, end, 4)
                    for name, hub in self._hubs.items():
                        if hub._color is not None:
                            pic_hub = image_hub.get(hub._color, img_hub)
                        else:
                            pic_hub = img_hub
                        (px, py) = position[name]
                        rectangle = pic_hub.get_rect(center=(px, py))
                        frame.blit(pic_hub, rectangle)
                        rect_txt = label_hub[name].get_rect()
                        rect_txt.midbottom = (
                            rectangle.centerx, rectangle.top - int(2 * scale))
                        frame.blit(label_hub[name], rect_txt)
                    now = pygame.time.get_ticks()
                    before = states[i]
                    after = states[min(i + 1, len(states) - 1)]
                    for drone, (px, py) in after.items():
                        bx, by = before[drone]
                        x = bx + (px - bx) * progress
                        y = by + (py - by) * progress
                        recta = pygame.Rect(0, 0, drone_size, drone_size)
                        recta.center = (int(x), int(y))
                        frame.blit(img_drone, recta)
                        rect_label = label_drone[drone].get_rect()
                        rect_label.midbottom = (
                            recta.centerx, recta.top - int(2 * scale))
                        frame.blit(label_drone[drone], rect_label)
                    counter = label_turn[i]
                    rect_turn = counter.get_rect()
                    rect_turn.bottomleft = (
                        int(50 * scale), height - int(10 * scale))
                    frame.blit(label_turn[i], rect_turn)
                pygame.display.update()
        except Exception as e:
            print(f"Error: {e}")
            sys.exit()
