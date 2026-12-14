import pygame

import pygame._sdl2 as sdl2

from ddframework.app import GameState, StateExit
from pgcooldown import Cooldown

import tnabxpr.config as C


# Don't make this a StateTemplate.  This should run outside the ecs.
class Message(GameState):
    def __init__(self, app, msg, duration=3):
        self.app = app

        label = C.FONTS.huge.render(msg, False, C.COLORS.default)
        self.texture = sdl2.Texture.from_surface(self.app.renderer, label)
        self.rect = label.get_rect(center=C.SCREEN.center)

        self.cooldown = Cooldown(duration)

    def dispatch_events(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                raise StateExit(-1)
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    raise StateExit(-1)
                elif e.key == pygame.K_SPACE:
                    raise StateExit(0)

    def update(self, dt):
        if self.cooldown.cold():
            raise StateExit(-1)

    def draw(self):
        self.texture.draw(dstrect=self.rect)
