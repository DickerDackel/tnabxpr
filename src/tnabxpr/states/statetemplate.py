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

import tnabxpr.compsys as tcs
import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.launchers import mk_base_sprite
from tnabxpr.types import ECSDomains


class _StateTemplate(GameState):
    def __init__(self, app):
        super().__init__(app)
        self.crond = CronD()
        self.layout = GridLayout.from_cellsize(self.app.logical_rect, 16, 16)

    def reset(self, *args, **kwargs):
        ecs.reset()
        G.space.clear()
        self.crond.heap.clear()

        # global -------------------------------------------------------
        ecs.add_system(cs.sys_mouse, cs.Comp.PRSA, cs.Comp.WANTS_MOUSE)
        ecs.add_system_to_domain(ECSDomains.GLOBAL, cs.sys_mouse)

        # Time based ---------------------------------------------------
        ecs.add_system(cs.sys_crond, cs.Comp.CROND)
        ecs.add_system(cs.sys_timer, cs.Comp.TIMER)
        ecs.add_system(cs.sys_emitter, cs.Comp.EMITTER, cs.Comp.PRSA)
        ecs.add_system_to_domain(ECSDomains.TIME_BASED,
                                 cs.sys_crond, cs.sys_timer, cs.sys_emitter)

        # Dynamics and mutators ----------------------------------------
        ecs.add_system(tcs.sys_prsa_from_nova, cs.Comp.PRSA, cs.Comp.NOVA_BODY, cs.Comp.PRSA_FROM_NOVA)
        ecs.add_system(tcs.sys_prsa_and_momentum_to_nova, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.NOVA_BODY, cs.Comp.PRSA_TO_NOVA)
        ecs.add_system(cs.sys_lerp_alpha, cs.Comp.LERP_ALPHA, cs.Comp.PRSA)
        ecs.add_system(cs.sys_lerp_angle, cs.Comp.LERP_ANGLE, cs.Comp.PRSA)
        ecs.add_system(cs.sys_lerp_momentum, cs.Comp.LERP_MOMENTUM, cs.Comp.PRSA)
        ecs.add_system(cs.sys_lerp_position, cs.Comp.LERP_POSITION, cs.Comp.PRSA)
        ecs.add_system(cs.sys_lerp_scale, cs.Comp.LERP_SCALE, cs.Comp.PRSA)
        ecs.add_system(cs.sys_sprite_anim, cs.Comp.SPRITE_ANIM)
        ecs.add_system(tcs.sys_shake, cs.Comp.SHAKE, cs.Comp.PRSA)
        ecs.add_system_to_domain(ECSDomains.DYNAMICS_MUTATORS,
                                 tcs.sys_prsa_from_nova,
                                 tcs.sys_prsa_and_momentum_to_nova,
                                 cs.sys_lerp_alpha, cs.sys_lerp_angle,
                                 cs.sys_lerp_momentum, cs.sys_lerp_position,
                                 cs.sys_lerp_scale, cs.sys_sprite_anim,
                                 tcs.sys_shake)

        # Aiming -------------------------------------------------------
        ecs.add_system(cs.sys_anchor, cs.Comp.PRSA, cs.Comp.ANCHOR)
        ecs.add_system(cs.sys_aim_at, cs.Comp.PRSA, cs.Comp.AIM_AT)
        ecs.add_system(cs.sys_align_momentum, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.ALIGN_MOMENTUM)
        ecs.add_system(cs.sys_align_with, cs.Comp.PRSA, cs.Comp.ALIGN_WITH)
        ecs.add_system(cs.sys_bounce, cs.Comp.PRSA, cs.Comp.SPRITE, cs.Comp.MOMENTUM, cs.Comp.WORLD)
        ecs.add_system_to_domain(ECSDomains.AIMING,
                                 cs.sys_anchor, cs.sys_aim_at,
                                 cs.sys_align_momentum, cs.sys_align_with,
                                 cs.sys_bounce)

        # Tracking -----------------------------------------------------
        ecs.add_system(cs.sys_track_direct, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.TRACK_DIRECT)
        ecs.add_system(cs.sys_track_propnav, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.TRACK_PROPNAV)
        ecs.add_system_to_domain(ECSDomains.TRACKING,
                                 cs.sys_track_direct, cs.sys_track_propnav)

        # Momentum mutators --------------------------------------------
        ecs.add_system(cs.sys_friction, cs.Comp.MOMENTUM, cs.Comp.FRICTION)
        ecs.add_system(cs.sys_gravity, cs.Comp.MOMENTUM, cs.Comp.GRAVITY)
        ecs.add_system(cs.sys_momentum, cs.Comp.PRSA, cs.Comp.MOMENTUM)
        ecs.add_system_to_domain(ECSDomains.MOMENTUM_MUTATORS,
                                 cs.sys_friction, cs.sys_gravity,
                                 cs.sys_momentum)

        # Lifecycle and reaping ----------------------------------------
        ecs.add_system(cs.sys_container, cs.Comp.PRSA, cs.Comp.CONTAINER)
        ecs.add_system(cs.sys_lifetime, cs.Comp.LIFETIME)
        ecs.add_system(cs.sys_followup, cs.Comp.IS_KILLED, cs.Comp.FOLLOWUP)
        ecs.add_system(cs.sys_kill_with_parent, cs.Comp.KILL_WITH_PARENT)
        ecs.add_system(cs.sys_reap, cs.Comp.IS_KILLED)
        ecs.add_system_to_domain(ECSDomains.LIFECYCLE,
                                 cs.sys_container, cs.sys_lifetime,
                                 cs.sys_followup, cs.sys_kill_with_parent,
                                 cs.sys_reap)

        G.mp = vec2(self.app.renderer.coordinates_from_window(pygame.mouse.get_pos()))
        G.mr = vec2(pygame.mouse.get_rel())
        G.mb = pygame.mouse.get_pressed()
        G.keys = pygame.key.get_pressed()

        print(f'{G.mr.x=:10.2f}  {self.app.clock.get_time():10.5f}')

    def restart(self, from_state, result):
        ...

    def dispatch_events(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                raise StateExit(-1)
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    raise StateExit(0)
                elif e.key == pygame.K_q and e.mod & pygame.KMOD_CTRL:
                    raise StateExit(-1)
            elif e.type == pygame.MOUSEBUTTONDOWN:
                ...
            elif e.type == pygame.MOUSEBUTTONUP:
                ...

        G.mp = vec2(self.app.renderer.coordinates_from_window(pygame.mouse.get_pos()))
        G.mr = vec2(pygame.mouse.get_rel())
        G.mb = pygame.mouse.get_pressed()
        G.keys = pygame.key.get_pressed()

    def dispatch_state(self, dt):
        ...

    def run_domains(self, dt):
        ecs.run_domain(ECSDomains.GLOBAL, mouse=G.mp)
        if not self.app.is_stacked(self):
            ecs.run_domain(ECSDomains.TIME_BASED)
        ecs.run_domain(ECSDomains.DYNAMICS_MUTATORS)
        ecs.run_domain(ECSDomains.AIMING)
        ecs.run_domain(ECSDomains.TRACKING, dt=dt)
        ecs.run_domain(ECSDomains.MOMENTUM_MUTATORS, dt=dt)
        ecs.run_domain(ECSDomains.LIFECYCLE)

    def update(self, dt):

        if not self.app.is_stacked(self):
            self.crond.update()

        G.space.step(dt)

        self.dispatch_state(dt)
        self.run_domains(dt)

    def draw(self):
        # debug_grid(self.app.renderer, self.layout)

        ecs.run_bulk_system(cs.sys_bulk_draw_sprites, cs.Comp.SPRITE, cs.Comp.PRSA, layered=True)

        # This is **slow**, only enable if relevant
        self.app.window.title = f'{self.app.title} - FPS: {self.app.current_fps:.3f}  Entities: {len(ecs.eidx)} cs.Components: {len(ecs.oidx)}'
