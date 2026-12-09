import pygame

import pygame._sdl2 as sdl2

from ddframework.app import StateExit
from pgcooldown import Cooldown

import tnabxpr.config as C

from tnabxpr.states.statetemplate import _StateTemplate


class Countdown(_StateTemplate):
    def __init__(self, app, from_=3):
        super().__init__(app)

        self.cd_countdown = Cooldown(1)
        self.numbers = iter(range(from_, -1, -1))
        self.update_label(next(self.numbers))

    def reset(self, *args, **kwargs):
        pass

    def dispatch_event(self, e):
        super().dispatch_event(e)

        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_SPACE:
                raise StateExit(0)
        elif e.type == pygame.MOUSEBUTTONDOWN:
            ...
        elif e.type == pygame.MOUSEBUTTONUP:
            ...

    def update_label(self, num):
        if num == 0:
            label = C.FONTS.huge.render('Go!', False, C.COLORS.default)
        else:
            label = C.FONTS.huge.render(str(num), False, C.COLORS.default)
        self.texture = sdl2.Texture.from_surface(self.app.renderer, label)
        self.rect = label.get_rect(center=C.SCREEN.center)

    def update(self, dt):
        print('UPDATE')
        if self.cd_countdown.cold():
            try:
                num = next(self.numbers)
            except StopIteration:
                raise StateExit(0)

            self.cd_countdown.reset()
            self.update_label(num)

    def draw(self):
        self.texture.draw(dstrect=self.rect)
