"""This is a template, not a class to inherit from!

Use a copy of it for your state.
"""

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

import tnabxpr.compsys as zcs
import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.launchers import mk_base_sprite, mk_mob_drop
from tnabxpr.statetemplate import _StateTemplate


sm = StateMachine()
sm.add('setup', 'run')
sm.add('run', None)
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
        {'setup': self.update_setup,
         'run':   self.update_run,
         'teardown': self.update_teardown}[self.state](dt)

    def run_domains(dt):
        ...

    def update_setup(self, dt):
        ...

        self.state = next(self.walker)

    def update_run(self, dt):
        ...
        self.state = next(self.walker)

    def update_teardown(self, dt):
        ...
        self.state = next(self.walker)

    def update(self, dt):
        super().update(dt)

    def draw(self):
        super().draw()

        # This is **slow**, only enable if relevant
        self.app.window.title = f'{self.app.title} - FPS: {self.app.current_fps:.3f}  Entities: {len(ecs.eidx)} cs.Components: {len(ecs.oidx)}'
