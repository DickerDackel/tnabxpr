import pygame

import pygame._sdl2 as sdl2

from ddframework.app import GameState, StateExit
from pgcooldown import LerpThing, LTRepeat

import tnabxpr.config as C


# Don't make this a StateTemplate.  This should run outside the ecs.
class State(GameState):
    def __init__(self, app):
        self.app = app

        label = C.FONTS.huge.render('PAUSE', False, C.COLORS.default)
        self.texture = sdl2.Texture.from_surface(self.app.renderer, label)
        self.rect = label.get_rect(center=C.SCREEN.center)

        self.blink = LerpThing(0, 1, 1, repeat=LTRepeat.LOOP)

    def reset(self, *args, **kwargs):
        ...

    def restart(self, from_state, result):
        ...

    def dispatch_events(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                raise StateExit(-1)
            elif e.type == pygame.KEYDOWN:
                if e.key in {pygame.K_ESCAPE, pygame.K_p}:
                    raise StateExit(-1)

    def update(self, dt):
        pass

    def draw(self):
        if self.blink < 0.5:
            self.texture.draw(dstrect=self.rect)


Pause = State
