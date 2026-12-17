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

COLORS = [pygame.Color(C.COLORS.kenney_white),
          pygame.Color(C.COLORS.kenney_darkbrown),
          pygame.Color(C.COLORS.kenney_brown),
          pygame.Color(C.COLORS.kenney_lightbrown),
          pygame.Color(C.COLORS.kenney_orange),
          pygame.Color(C.COLORS.kenney_yellow),
          pygame.Color(C.COLORS.kenney_green),
          pygame.Color(C.COLORS.kenney_blue)]


def complement(col):
    return pygame.Color(int(col) ^ 0xffffff00)


def generate_card(renderer):
    base_color = choice(COLORS)
    suit_color = complement(base_color)

    front = CardFront(suit=f'tileset_legacy.{choice(SUITS)}', color=suit_color)
    back = CardBack(pattern=choice(list(CardBackFace)), color=suit_color)
    card = Cardbash(front,
                    back,
                    border_color='black',
                    background_color=base_color)
    res = kitbash_card(card, sheet='card-kitbash', renderer=renderer)
    return res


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


        self.cd_switch = Cooldown(0.25)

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
        pos = vec2(screen.center)
        self.back.draw(dstrect=self.front.get_rect(center=pos + vec2(10, 0)))
        self.front.draw(dstrect=self.front.get_rect(center=pos - vec2(10, 0)))
