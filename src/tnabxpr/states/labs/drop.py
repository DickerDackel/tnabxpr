from functools import partial
from random import random

import pygame
import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.statemachine import StateMachine
from pgcooldown import Cooldown, CronD

import tnabxpr.compsys as tcs
import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.launchers import mk_mob_drop


sm = StateMachine()
sm.add('setup', 'run')
sm.add('run', None)


class State(GameState):
    def __init__(self, app):
        self.app = app
        self.crond = CronD()
        self.paused = None

    def reset(self, *args, **kwargs):
        ecs.reset()
        self.paused = False
        self.crond.heap = []

        self.walker = sm.walker()
        self.state = next(self.walker)

        self.playfield_grid = GridLayout.from_cells(C.COLUMNS, C.ROWS, C.TILESIZE)
        self.playfield_grid.center = self.app.logical_rect.center

        self.drop_cooldown = Cooldown(2 * C.MOB_MARCH_COOLDOWN, cold=True)

    def restart(self, from_state, result):
        ...

    def dispatch_events(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                raise StateExit(-1)
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    raise StateExit(0)
                if e.key == pygame.K_q and e.mod & pygame.KMOD_CTRL:
                    raise StateExit(-1)
                elif e.key == pygame.K_p:
                    self.paused = not self.paused
            elif e.type == pygame.MOUSEBUTTONDOWN:
                ...
            elif e.type == pygame.MOUSEBUTTONUP:
                ...

        G.mp = self.app.renderer.coordinates_from_window(pygame.mouse.get_pos())
        G.mb = pygame.mouse.get_pressed()
        G.keys = pygame.key.get_pressed()

    def launch_squadron(self):
        for y in range(5):
            for x in range(10):
                pos = self.playfield_grid(3 + x, 2 + y, 1, 1).center
                callback = partial(mk_mob_drop, pos)
                t = 10 * random()
                self.crond.add(Cooldown(t), callback)

        def start_marching():
            def start_marching(entities):
                for eid, _ in entities:
                    march_cooldown = Cooldown(C.MOB_MARCH_COOLDOWN)
                    ecs.add_component(eid, cs.Comp.MARCH_COOLDOWN, march_cooldown)
                    ecs.add_component(eid, cs.Comp.IS_MOB, True)
                    ecs.remove_component(eid, cs.Comp.IS_SQUADRON)

            ecs.run_bulk_system(start_marching, cs.Comp.IS_SQUADRON)

        self.crond.add(Cooldown(12), start_marching)

    def update_setup(self, dt):
        self.state = next(self.walker)
        self.launch_squadron()

    def update_run(self, dt):
        ...

    def update(self, dt):
        if self.paused: return

        {'setup': self.update_setup,
         'run':   self.update_run}[self.state](dt)

        self.crond.update()

        # global -------------------------------------------------------
        ecs.run_system(cs.sys_mouse, cs.Comp.PRSA, cs.Comp.WANTS_MOUSE, mouse=G.mp)

        # Time based ---------------------------------------------------
        ecs.run_system(cs.sys_crond, cs.Comp.CROND)
        ecs.run_system(cs.sys_timer, cs.Comp.TIMER)
        ecs.run_system(cs.sys_emitter, cs.Comp.EMITTER, cs.Comp.PRSA)

        # Dynamics and mutators ----------------------------------------
        ecs.run_system(cs.sys_lerp_alpha, cs.Comp.LERP_ALPHA, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_angle, cs.Comp.LERP_ANGLE, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_momentum, cs.Comp.LERP_MOMENTUM, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_position, cs.Comp.LERP_POSITION, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_scale, cs.Comp.LERP_SCALE, cs.Comp.PRSA)
        ecs.run_system(cs.sys_sprite_anim, cs.Comp.SPRITE_ANIM)

        # Aiming and tracking ------------------------------------------
        ecs.run_system(cs.sys_anchor, cs.Comp.PRSA, cs.Comp.ANCHOR)
        ecs.run_system(cs.sys_aim_at, cs.Comp.PRSA, cs.Comp.ANCHOR)
        ecs.run_system(cs.sys_align_momentum, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.ALIGN_MOMENTUM)
        ecs.run_system(cs.sys_align_with, cs.Comp.PRSA, cs.Comp.ALIGN_WITH)
        ecs.run_system(cs.sys_track_direct, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.TRACK_DIRECT, dt=dt)
        ecs.run_system(cs.sys_track_propnav, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.TRACK_PROPNAV, dt=dt)
        ecs.run_system(cs.sys_bounce, cs.Comp.PRSA, cs.Comp.SPRITE, cs.Comp.MOMENTUM, cs.Comp.WORLD)

        # Momentum mutators --------------------------------------------
        ecs.run_system(cs.sys_friction, cs.Comp.MOMENTUM, cs.Comp.FRICTION, dt=dt)
        ecs.run_system(cs.sys_gravity, cs.Comp.MOMENTUM, cs.Comp.GRAVITY, dt=dt)
        ecs.run_system(cs.sys_momentum, cs.Comp.PRSA, cs.Comp.MOMENTUM, dt=dt)
        ecs.run_system(tcs.sys_march, cs.Comp.PRSA, cs.Comp.MARCH_COOLDOWN)

        # Lifecycle and reaping ----------------------------------------
        ecs.run_system(cs.sys_container, cs.Comp.PRSA, cs.Comp.CONTAINER)
        ecs.run_system(cs.sys_lifetime, cs.Comp.LIFETIME)
        ecs.run_system(cs.sys_followup, cs.Comp.IS_KILLED, cs.Comp.FOLLOWUP)
        ecs.run_system(cs.sys_kill_with_parent, cs.Comp.KILL_WITH_PARENT)
        ecs.run_system(cs.sys_reap, cs.Comp.IS_KILLED)

    def draw(self):
        ecs.run_bulk_system(cs.sys_bulk_draw_sprites, cs.Comp.SPRITE, cs.Comp.PRSA, layered=True)

        debug_grid(self.app.renderer, self.playfield_grid)

        self.app.window.title = f'{self.app.title} - FPS: {self.app.current_fps:.3f}  Entities: {len(ecs.eidx)} cs.Components: {len(ecs.oidx)}'
