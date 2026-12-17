"""This is a template, not a class to inherit from!

Use a copy of it for your state.  Note that all the empty functions calling
super, can also just be removed.  They're in here as documentation for what is
available.

"""

from functools import partial
from itertools import chain
from random import choice, random

import glm
import pygame
import tinyecs as ecs
import tinyecs.compsys as cs

from aenum import extend_enum
from ddframework.app import GameState, StateExit
from ddframework.cache import cache as CACHE
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.statemachine import StateMachine
from glm import vec2
from pgcooldown import Cooldown, CronD, LerpThing, LTRepeat

import tnabxpr.compsys as tcs
import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.cardbash import Cardbash, CardFront, CardBack, CardBackFace
from tnabxpr.launchers import mk_base_sprite, mk_mob_drop
from tnabxpr.novahelpers import nova_update_collision_filter, remove_entity_from_nova
from tnabxpr.states.statetemplate import _StateTemplate
from tnabxpr.types import Entity, NovaCollisionGroup, SpriteLayer
from tnabxpr.utils import add_followup, draw_circle
from tnabxpr.cardbash import kitbash_card

SUITS = list(chain(CACHE['collection']['health'],
                   CACHE['collection']['mobs'],
                   CACHE['collection']['armor'],
                   CACHE['collection']['melee'],
                   CACHE['collection']['range'],
                   CACHE['collection']['score'],
                   CACHE['collection']['poison'],
                   CACHE['collection']['health']))

COLORS = [C.COLORS.kenney_white,
          C.COLORS.kenney_darkbrown,
          C.COLORS.kenney_brown,
          C.COLORS.kenney_lightbrown,
          C.COLORS.kenney_orange,
          C.COLORS.kenney_yellow,
          C.COLORS.kenney_green,
          C.COLORS.kenney_blue]


def generate_card(renderer):
    front = CardFront(suit=f'tileset_legacy.{choice(SUITS)}',
                      color=choice(COLORS), scale=2)
    back = CardBack(pattern=choice(list(CardBackFace)))
    card = Cardbash(front,
                    back,
                    border_color=choice(COLORS),
                    background_color=choice(COLORS))
    return kitbash_card(card, sheet='card-kitbash', renderer=renderer)


sm = StateMachine()
sm.add('setup', 'run')
sm.add('run', 'teardown')
sm.add('teardown', None)


class State(_StateTemplate):
    def __init__(self, app):
        super().__init__(app)

    def reset(self, *args, **kwargs):
        super().reset()
        self.walker = sm.walker()
        self.state = next(self.walker)


        self.cd_switch = Cooldown(0.5)

    def restart(self, from_state, result):
        super().restart()
        ...

    def dispatch_events(self, events):
        super().dispatch_events(events)
        for e in events:
           if e.type == pygame.KEYDOWN:
               ...
           elif e.type == pygame.MOUSEBUTTONDOWN:
               ...
           elif e.type == pygame.MOUSEBUTTONUP:
               ...

    def dispatch_state(self, dt):
        {'setup': self.phase_setup,
         'run':   self.phase_run,
         'teardown': self.phase_teardown}[self.state](dt)

    def run_domains(self, dt):
        super().run_domains(dt)
        ...

    def phase_setup(self, dt):
        self.front, self.back = generate_card(self.app.renderer)

        self.state = next(self.walker)

    def phase_run(self, dt):
        return
        if self.cd_switch.cold():
            self.cd_switch.reset()
            self.front, self.back = generate_card(self.app.renderer)

    def phase_teardown(self, dt):
        ...
        self.state = next(self.walker)

    def update(self, dt):
        super().update(dt)

    def draw(self):
        super().draw()

        screen = self.app.logical_rect
        # self.front.draw(dstrect=self.front.get_rect(center=(screen.width / 3, screen.centery)))
        # self.front.draw(dstrect=self.front.get_rect(center=(2 * screen.width / 3, screen.centery)))

        t = CACHE['texture']['card-kitbash']
        r = CACHE['atlas']['card-kitbash']['frame-tl']
        t.draw(srcrect=pygame.Rect(0, 0, 16, 16), dstrect=r)
