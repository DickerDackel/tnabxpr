"""This is a template, not a class to inherit from!

Use a copy of it for your state.
"""

from functools import partial
from random import random

import glm
import pygame
import tinyecs as ecs
import tinyecs.compsys as cs

from aenum import extend_enum
from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.statemachine import StateMachine
from glm import vec2
from pgcooldown import Cooldown, CronD, LerpThing, LTRepeat

import tnabxpr.compsys as tcs
import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.launchers import mk_base_sprite, mk_mob_drop
from tnabxpr.states.statetemplate import _StateTemplate
from tnabxpr.types import ECSDomains, Entity, NovaCollisionGroup, SpriteLayer
from tnabxpr.utils import nova_update_collision_filter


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
        ...

    def restart(self, from_state, result):
        super().restart()
        ...

    def dispatch_event(self, e):
        super().dispatch_event(e)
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
        ecs.run_domain(ECSDomains.GLOBAL, mouse=G.mp)
        if not self.app.is_stacked(self):
            ecs.run_domain(ECSDomains.TIME_BASED)
        ecs.run_domain(ECSDomains.DYNAMICS_MUTATORS)
        ecs.run_domain(ECSDomains.AIMING)
        ecs.run_system(tcs.sys_orbit_aim, cs.Comp.PRSA, cs.Comp.ORBIT_AIM)
        ecs.run_domain(ECSDomains.TRACKING, dt=dt)
        ecs.run_domain(ECSDomains.MOMENTUM_MUTATORS, dt=dt)
        ecs.run_domain(ECSDomains.LIFECYCLE)

    def phase_setup(self, dt):
        eid = ecs.create_entity('mouse')
        ecs.add_component(eid, cs.Comp.PRSA, cs.PRSA(pos=G.mp))
        ecs.add_component(eid, cs.Comp.WANTS_MOUSE, True)

        eid = mk_base_sprite('tileset_legacy', '25', self.layout.canvas.center, eid='player')

        eid = mk_base_sprite('tileset_legacy', '696', vec2(-100, -100), eid='cursor')
        ecs.add_component(eid, cs.Comp.ORBIT_AIM, tcs.OrbitAim(anchor='player', target='mouse', radius=C.PLAYER_AIM_RADIUS))
        ecs.add_component(eid, cs.Comp.AIM_AT, 'mouse')

        self.state = next(self.walker)

    def phase_run(self, dt):
        ...
        # self.state = next(self.walker)

    def phase_teardown(self, dt):
        ...
        raise StateExit(0)

    def update(self, dt):
        super().update(dt)

    def draw(self):
        debug_grid(self.app.renderer, self.layout)

        super().draw()

        # This is **slow**, only enable if relevant
        self.app.window.title = f'{self.app.title} - FPS: {self.app.current_fps:.3f}  Entities: {len(ecs.eidx)} cs.Components: {len(ecs.oidx)}'
