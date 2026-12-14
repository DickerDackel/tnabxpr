from functools import partial

import pygame

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from glm import vec2
from pgcooldown import Cooldown, CronD, LerpThing
from rpeasings import easings

import tnabxpr.config as C
import tnabxpr.globals as G
import tnabxpr.compsys as tcs

from tnabxpr.launchers import mk_base_sprite, mk_blinking_text
from tnabxpr.states.statetemplate import _StateTemplate
from tnabxpr.utils import sprite_from_text


class _BaseState(_StateTemplate):
    def __init__(self, app, press_enter=True):
        super().__init__(app)
        self.press_enter = press_enter
        self.cd_state = Cooldown(C.STATE_SWITCH_COOLDOWN)
        self.layout = GridLayout(self.app.logical_rect, 3, 12)

    def reset(self, *args, **kwargs):
        super().reset()
        self.cd_state.reset()

        if self.press_enter:
            pos = self.layout(1, 9).center
            mk_blinking_text(0.5, self.crond, 'Press <ENTER> to start', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

    def dispatch_events(self, events):
        super().dispatch_events(events)
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:
                    raise StateExit(0)
                elif e.key == pygame.K_RETURN and self.press_enter:
                    raise StateExit(1)

    def update(self, dt):
        if self.cd_state.cold():
            raise StateExit(0)
        super().update(dt)

    def draw(self):
        super().draw()
