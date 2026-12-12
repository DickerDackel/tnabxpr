from heapq import nlargest

import pygame

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from glm import vec2
from pgcooldown import Cooldown, LerpThing

import tnabxpr.config as C
import tnabxpr.compsys as tcs

from tnabxpr.highscoretable import highscoretable
from tnabxpr.launchers import mk_text_label
from tnabxpr.states.basestate import _BaseState

class Highscores(_BaseState):
    def __init__(self, app):
        super().__init__(app, press_enter=True)

    def reset(self, *args, **kwargs):
        super().reset()

        pos = self.layout(1, 2).center
        mk_text_label('Highscores', pos, C.FONTS.huge, C.COLORS.default, self.app.renderer)

        l = len(highscoretable)
        for i, (score, initials) in enumerate(nlargest(l, highscoretable)):
            if i < l // 2:
                pos = self.layout(1, 3 + i).bottomleft
                mk_text_label(f'{initials}...{score:>08}', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)
            else:
                pos = self.layout(1, 3 + i - (l // 2)).bottomright
                mk_text_label(f'{initials} - {score:>08}', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)


State = Highscores
