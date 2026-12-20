"""This is a template, not a class to inherit from!

Use a copy of it for your state.  Note that all the empty functions calling
super, can also just be removed.  They're in here as documentation for what is
available.

"""

from functools import partial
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

import patternengine as pe
import tnabxpr.compsys as tcs
import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.launchers import mk_base_sprite, mk_mob_drop
from tnabxpr.novahelpers import nova_update_collision_filter, remove_entity_from_nova
from tnabxpr.states.statetemplate import _StateTemplate
from tnabxpr.types import Entity, NovaCollisionGroup, SpriteLayer
from tnabxpr.utils import add_followup, draw_circle


sm = StateMachine()
sm.add('setup', 'run')
sm.add('run', 'teardown')
sm.add('teardown', None)


def ze_factory(pos, momentum, anchor, speed, sprite, world):
    momentum *= speed
    tname = choice(CACHE['collection']['kp-all'])

    eid = mk_base_sprite('kenney-particles-16x16', tname, pos, layer=SpriteLayer.BULLETS)
    ecs.add_component(eid, cs.Comp.MOMENTUM, momentum)


def mk_emitter_1(pos):
    prsa = cs.PRSA(pos=pos)
    heartbeat = pe.Heartbeat(1)
    ring = pe.Ring(0, 24)
    bullet_source = pe.BulletSource(24, ring, heartbeat)
    stack = pe.Stack(bullet_source, 5, 1.1)
    emitter = pe.Emitter(stack, ze_factory)

    lerp_angle = LerpThing(0, 360, 7 / 3, repeat=LTRepeat.LOOP)

    eid = ecs.create_entity('emitter-a')
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.LERP_ANGLE, lerp_angle)
    ecs.add_component(eid, cs.Comp.Emitter, emitter)


class State(_StateTemplate):
    def __init__(self, app):
        super().__init__(app)

    def reset(self, *args, **kwargs):
        super().reset()
        self.walker = sm.walker()
        self.state = next(self.walker)

        center = self.app.logical_rect.center
        mk_emitter_1(center)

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
        ...

        self.state = next(self.walker)

    def phase_run(self, dt):
        ...
        self.state = next(self.walker)

    def phase_teardown(self, dt):
        ...
        self.state = next(self.walker)

    def update(self, dt):
        super().update(dt)

    def draw(self):
        super().draw()
