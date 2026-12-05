from functools import partial
from random import random

import pygame
import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.statemachine import StateMachine
from glm import vec2
from pgcooldown import Cooldown, CronD, LerpThing, LTRepeat

import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.launchers import mk_base_sprite, mk_mob_drop
from tnabxpr.states.statetemplate import _StateTemplate


class State(_StateTemplate):
    def __init__(self, app):
        super().__init__(app)

    def reset(self, *args, **kwargs):
        super().reset()

        lerp_scale = LerpThing(0.1, 2, 2, repeat=LTRepeat.OFF)
        lerp_angle = LerpThing(0, 360, 3, repeat=LTRepeat.LOOP)

        eid = mk_base_sprite('tileset_legacy', '617', self.app.logical_rect.center, scale=2, eid='test', anchor='midbottom')
        # ecs.add_component(eid, cs.Comp.MOMENTUM, momentum)
        ecs.add_component(eid, cs.Comp.LERP_ANGLE, lerp_angle)
        ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
        prsa = ecs.comp_of_eid(eid, cs.Comp.PRSA)
        prsa.scale = 2

    def draw(self):
        super().draw()

        prsa = ecs.comp_of_eid('test', cs.Comp.PRSA)

        r = self.app.renderer
        x, y = prsa.pos
        w, h = self.app.logical_rect.size

        bkp_draw_color = r.draw_color
        r.draw_color = 'yellow'

        r.draw_line((0, y), (w, y))
        r.draw_line((x, 0), (x, h))

        r.draw_color = bkp_draw_color
