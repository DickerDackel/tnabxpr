from functools import partial

import pygame

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.cache import cache as CACHE
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.soundpool import play_sound
from glm import vec2
from pgcooldown import Cooldown, CronD, LerpThing
from rpeasings import easings

import tnabxpr.config as C
import tnabxpr.globals as G
import tnabxpr.compsys as tcs

from tnabxpr.launchers import mk_base_sprite, mk_text_label
from tnabxpr.states.basestate import _BaseState
from tnabxpr.utils import sprite_from_text


def mk_slider(spritesheet, name, p0, p1, duration, *args, **kwargs):
    p0, p1 = vec2(p0), vec2(p1)

    lt = LerpThing(0, 1, duration, ease=easings['out_quint'])
    delta = p1 - p0
    lerp_position = cs.LerpPosition(p0, delta, lt)

    eid = mk_base_sprite(spritesheet, name, p0, *args, **kwargs)
    ecs.add_component(eid, cs.Comp.LERP_POSITION, lerp_position)


class Splash(_BaseState):
    def __init__(self, app):
        super().__init__(app)

    def reset(self, *args, **kwargs):
        super().reset()

        pos = self.layout(1, 2).center
        mk_text_label('Dackelsoft', pos, C.FONTS.huge, C.COLORS.default, self.app.renderer)

        r = self.layout(0, 4)
        job = partial(mk_slider,
                      'dickerdackel', '0',
                      (r.left -.100, r.centery),
                      r.midright,
                      0.5)
        def screech():
            play_sound(CACHE['audio']['car-breaks'])

        self.crond.add(Cooldown(0.5), job)
        self.crond.add(Cooldown(0.5), screech)

        r = self.layout(2, 4)
        job = partial(mk_slider,
                      'pygame-ce-logo', '0',
                      (r.right +.100, r.centery),
                      r.midleft,
                      0.5, scale=0.5)

        self.crond.add(Cooldown(1.0), job)
        self.crond.add(Cooldown(1.0), screech)

        def callback():
            play_sound(CACHE['audio']['honk'])
            pos = self.layout(1, 6).midbottom
            eid = mk_text_label('tinyecs', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

        self.crond.add(Cooldown(1.5), callback)

        def callback():
            play_sound(CACHE['audio']['honk'])
            pos = self.layout(0, 7).bottomright
            eid = mk_text_label('patternengine', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

        self.crond.add(Cooldown(2.25), callback)

        def callback():
            play_sound(CACHE['audio']['honk'])
            pos = self.layout(2, 7).bottomleft
            eid = mk_text_label('nova physics', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

        self.crond.add(Cooldown(2.6), callback)


State = Splash
