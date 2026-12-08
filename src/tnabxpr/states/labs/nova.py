"""This is a template, not a class to inherit from!

Use a copy of it for your state.
"""

from functools import partial
from pprint import pprint
from random import random

import nova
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
from tnabxpr.types import Entity, NovaCollisionGroup, SpriteLayer
from tnabxpr.utils import nova_update_collision_filter

extend_enum(cs.Comp, 'COLOR')
extend_enum(cs.Comp, 'IS_CIRCLE')
extend_enum(cs.Comp, 'RADIUS')


sm = StateMachine()
sm.add('setup', 'run')
sm.add('run', 'teardown')
sm.add('teardown', 'setup')

MATERIAL = nova.Material(restitution=1.0, friction=0.0)
TARGET_RADIUS = 16
TARGET_SPACING = 1
BALL_RADIUS = 12


def nova_update_collision_filter(body, enabled=None, group=None, category=None, mask=None):
    cf = body.collision_filter
    if enabled  is not None: cf.enabled  = enabled  # noqa:
    if group    is not None: cf.group    = group
    if category is not None: cf.category = category
    if mask     is not None: cf.mask     = mask
    body.collision_filter = cf


def cleanup_nova(eid):
    if not ecs.eid_has(eid, cs.Comp.NOVA_BODY): return

    body = ecs.comp_of_eid(eid, cs.Comp.NOVA_BODY)
    ecs.remove_component(eid, cs.Comp.NOVA_BODY)
    G.space.remove_rigidbody(body)


def mk_target(pos):
    prsa = cs.PRSA(pos=pos)

    material = nova.Material(density=10, restitution=1.0)
    body = nova.RigidBody(type=nova.RigidBodyType.DYNAMIC,
                          material=material,
                          position=nova.Vector2(*pos))
    body.linear_damping_scale = 9000
    shape = nova.ShapeFactory.circle(TARGET_RADIUS)
    body.add_shape(shape)
    body.linear_velocity = nova.Vector2(0, 0)
    nova_update_collision_filter(body, category=NovaCollisionGroup.ENEMIES,
                                 mask=(NovaCollisionGroup.BALLS
                                       | NovaCollisionGroup.ENEMIES))
    G.space.add_rigidbody(body)

    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.IS_CIRCLE, True)
    ecs.add_component(eid, cs.Comp.IS_MOB, True)
    ecs.add_component(eid, cs.Comp.COLOR, 'yellow')
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.RADIUS, TARGET_RADIUS)
    ecs.add_component(eid, cs.Comp.PRSA_FROM_NOVA, True)
    ecs.add_component(eid, cs.Comp.NOVA_BODY, body)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, cleanup_nova)


def mk_targets(center, width, height):
    width = height = 2

    def scale_up(n):
        return (n + 1) * 2 * (TARGET_RADIUS + TARGET_SPACING)

    p0 = vec2(center[0] - scale_up(width) / 2,
              center[1] - scale_up(height) / 2)
    print(p0, center)
    for y in range(height):
        for x in range(width):
            delta = vec2(scale_up(x), scale_up(y))
            mk_target(p0 + delta)


def mk_ball(pos, aim):
    pos = vec2(pos)
    aim = vec2(aim)
    momentum = aim - pos

    prsa = cs.PRSA(pos=pos)

    body = nova.RigidBody(type=nova.RigidBodyType.DYNAMIC,
                          material=MATERIAL,
                          position=nova.Vector2(*pos))
    shape = nova.ShapeFactory.circle(BALL_RADIUS)
    body.add_shape(shape)
    body.linear_velocity = nova.Vector2(*momentum)
    nova_update_collision_filter(body, category=NovaCollisionGroup.BALLS,
                                 mask=(NovaCollisionGroup.ENEMIES))
    G.space.add_rigidbody(body)
    print(f'{pos=}  {aim=}  {body.position=}  {body.linear_velocity=}')


    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.IS_CIRCLE, True)
    ecs.add_component(eid, cs.Comp.IS_BALL, True)
    ecs.add_component(eid, cs.Comp.COLOR, 'cyan')
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.RADIUS, 12)
    ecs.add_component(eid, cs.Comp.PRSA_FROM_NOVA, True)
    ecs.add_component(eid, cs.Comp.NOVA_BODY, body)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, cleanup_nova)


class State(_StateTemplate):
    def __init__(self, app):
        super().__init__(app)

    def reset(self, *args, **kwargs):
        super().reset()
        self.walker = sm.walker()
        self.state = next(self.walker)
        pygame.mouse.set_visible(True)
        self.ball_pos = vec2(self.layout.canvas.center + vec2(-200, 0))
        self.ball_aim = vec2(self.layout.canvas.center)

    def restart(self, from_state, result):
        super().restart()
        ...

    def dispatch_event(self, e):
        super().dispatch_event(e)
        if e.type == pygame.KEYDOWN:
            ...
        elif e.type == pygame.MOUSEBUTTONDOWN:
            if e.button == 1:
                self.ball_pos = vec2(e.pos)
            elif e.button == 3:
                self.ball_aim = vec2(e.pos)
        elif e.type == pygame.MOUSEBUTTONUP:
            ...

    def again(self):
        for eid, (body, _) in ecs.eids_by_cids(cs.Comp.NOVA_BODY, cs.Comp.IS_BALL):
            G.space.remove_rigidbody(body)
            ecs.remove_entity(eid)

        # mk_targets(self.layout.canvas.center, 5, 5)
        mk_ball(self.ball_pos, self.ball_aim)

    def dispatch_state(self, dt):
        {'setup': self.phase_setup,
         'run':   self.phase_run,
         'teardown': self.phase_teardown}[self.state](dt)

    # def run_domains(self, dt):
    #     ...

    def phase_setup(self, dt):
        print('setup')

        mk_targets(self.layout.canvas.center, 5, 5)
        self.crond.add(Cooldown(3, cold=True), self.again, repeat=True)
        self.state = next(self.walker)

    def phase_run(self, dt):
        print(self.ball_pos)
        def sys_print(eid, body):
            print(body.position, body.linear_velocity)

        # ecs.run_system(sys_print, cs.Comp.NOVA_BODY)
        # self.state = next(self.walker)

    def phase_teardown(self, dt):
        ...
        self.state = next(self.walker)

    def draw(self):
        r = self.app.renderer
        debug_grid(r, self.layout)

        super().draw()

        def sys_dump(eid, prsa, body, is_ball):
            print(f'Current: {prsa.pos=}  {body.position=}')

        ecs.run_system(sys_dump, cs.Comp.PRSA, cs.Comp.NOVA_BODY, cs.Comp.IS_BALL)

        bkp_color = r.draw_color

        r.draw_color = 'yellow'
        ecs.run_system(tcs.sys_draw_circle, cs.Comp.PRSA, cs.Comp.RADIUS, cs.Comp.IS_CIRCLE, renderer=self.app.renderer, steps=18)

        r.draw_color = 'red'
        r.draw_line((self.ball_pos[0], 0), (self.ball_pos[0], self.app.logical_rect.bottom))
        r.draw_line((0, self.ball_pos[1]), (self.app.logical_rect.right, self.ball_pos[1]))

        r.draw_color = 'green'
        r.draw_line((self.ball_aim[0], 0), (self.ball_aim[0], self.app.logical_rect.bottom))
        r.draw_line((0, self.ball_aim[1]), (self.app.logical_rect.right, self.ball_aim[1]))

        r.draw_color = 'cyan'
        self.app.renderer.draw_line(self.ball_pos, self.ball_aim)

        r.draw_color = 'green'
        self.app.renderer.draw_line(self.ball_pos, G.mp)

        r.draw_color = bkp_color

        # This is **slow**, only enable if relevant
        self.app.window.title = f'{self.app.title} - FPS: {self.app.current_fps:.3f}  Entities: {len(ecs.eidx)} cs.Components: {len(ecs.oidx)}'
