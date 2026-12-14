from random import choice, random

import pygame

import pygame._sdl2 as sdl2
import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.cache import cache as CACHE
from pgcooldown import Cooldown, CronD, LerpThing

import tnabxpr.config as C
import tnabxpr.compsys as tcs

from tnabxpr.states.basestate import _BaseState

from tnabxpr.launchers import mk_blinking_text, mk_base_sprite


def _get_random_sprite(sprite_list):
    sheet, name = choice(sprite_list)
    texture = CACHE['texture'][sheet]
    srcrect = CACHE['atlas'][sheet][name]
    return cs.TSprite(texture, srcrect, scale=6)


class SelfCheck(_BaseState):
    def __init__(self, app, press_enter=False):
        super().__init__(app, press_enter)

    def reset(self, *args, **kwargs):
        super().reset()

        pos = self.layout(1, 2).center
        mk_blinking_text(0.5, self.crond, 'SELFCHECK', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

        pos = self.layout.canvas.center
        prsa = cs.PRSA(pos=pos)

        sheet = 'tileset_legacy'
        sprites = list(CACHE['atlas'][sheet])
        sprites.remove('__texture__')

        eid = ecs.create_entity()
        ecs.add_component(eid, cs.Comp.PRSA, prsa)

        def cronjob():
            name = choice(sprites)

            sprite = cs.TSprite(CACHE['texture'][sheet], CACHE['atlas'][sheet][name], scale=6)
            ecs.add_component(eid, cs.Comp.SPRITE, sprite)

        self.crond.add(0.1, cronjob, True)


State = SelfCheck
