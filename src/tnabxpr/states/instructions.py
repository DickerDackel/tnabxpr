import pygame

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from glm import vec2
from pgcooldown import Cooldown, LerpThing

import tnabxpr.config as C
import tnabxpr.compsys as tcs

from tnabxpr.launchers import mk_base_sprite, mk_text_label
from tnabxpr.states.basestate import _BaseState


class Instructions(_BaseState):
    def __init__(self, app):
        super().__init__(app, press_enter=True)

    def reset(self, *args, **kwargs):
        super().reset()

        pos = self.layout(1, 2).center
        mk_text_label('Instructions', pos, C.FONTS.huge, C.COLORS.default, self.app.renderer)

        pos = self.layout(1, 4).midleft
        mk_text_label(f'{"Move player":<20}', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

        pos = vec2(self.layout(1, 4).midright) + vec2(0, -8)
        mk_base_sprite('tilemap', 'w', pos)

        pos += vec2(-16, 16)
        mk_base_sprite('tilemap', 'a', pos)

        pos[0] += 16
        mk_base_sprite('tilemap', 's', pos)

        pos[0] += 16
        mk_base_sprite('tilemap', 'd', pos)

        pos = self.layout(1, 5).midleft
        mk_text_label(f'{"Move crosshair":<20}', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

        pos = list(self.layout(1, 5).midright)
        mk_base_sprite('tilemap', 'mouse', pos)

        pos = self.layout(1, 6).midleft
        mk_text_label(f'{"Fire ball":<20}', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

        pos = list(self.layout(1, 6).midright)
        mk_base_sprite('tilemap', 'mouse-rb', pos)

        pos = self.layout(1, 7).midbottom
        mk_text_label('Catch balls by getting close to them', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)


State = Instructions
