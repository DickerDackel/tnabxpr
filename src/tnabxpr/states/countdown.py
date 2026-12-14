import pygame

import pygame._sdl2 as sdl2

from ddframework.app import GameState, StateExit
from pgcooldown import Cooldown

import tnabxpr.config as C


class State(GameState):
    def __init__(self, app, from_=3):
        self.app = app

        self.cd_countdown = Cooldown(1)
        self.numbers = iter(range(from_, -1, -1))
        self.update_label(next(self.numbers))

    def dispatch_events(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                raise StateExit(-1)
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    raise StateExit(-1)
                elif e.key == pygame.K_SPACE:
                    self.cd_countdown.reset()
                    self.next_num()

    def update_label(self, num):
        if num == 0:
            label = C.FONTS.huge.render('Go!', False, C.COLORS.default)
        else:
            label = C.FONTS.huge.render(str(num), False, C.COLORS.default)
        self.texture = sdl2.Texture.from_surface(self.app.renderer, label)
        self.rect = label.get_rect(center=C.SCREEN.center)

    def update(self, dt):
        if self.cd_countdown.cold():
            self.cd_countdown.reset()
            self.next_num()

    def draw(self):
        self.texture.draw(dstrect=self.rect)

    def next_num(self):
        try:
            num = next(self.numbers)
        except StopIteration:
            raise StateExit(-1)

        self.update_label(num)


Countdown = State
