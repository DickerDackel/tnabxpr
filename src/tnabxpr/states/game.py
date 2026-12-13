from enum import StrEnum, auto
from functools import partial
from pprint import pprint
from random import choice, randint, random

import glm
import nova
import pygame
import pygame._sdl2 as sdl2

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit, StackPermissions
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.soundpool import play_sound, pause_all_sounds, unpause_all_sounds
from ddframework.statemachine import StateMachine
from ddframework.cache import cache as CACHE
from glm import vec2
from nova.models import CollisionFilter
from pgcooldown import Cooldown, CronD

import tnabxpr.compsys as tcs
import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.launchers import (mk_aim, mk_ball, mk_ball_slot, mk_cardstack,
                               mk_crosshair, mk_loot_drop, mk_mob_drop,
                               mk_passthrough_ball, mk_player, mk_playfield,
                               mk_shaker)
from tnabxpr.novahelpers import nova_update_collision_filter, remove_entity_from_nova, nv_move_towards
from tnabxpr.utils import add_followup, draw_circle
from tnabxpr.types import ECSDomains, Entity, NovaCollisionGroup, SpriteLayer
from tnabxpr.states.pause import Pause
from tnabxpr.states.countdown import Countdown
from tnabxpr.states.message import Message
from tnabxpr.wave import read_level
from tnabxpr.states.statetemplate import _StateTemplate


class Phases(StrEnum):
    SETUP = auto()
    SWITCH_LEVEL = auto()
    COUNTDOWN = auto()
    LOAD_LEVEL = auto()
    PLAY = auto()
    YEAH = auto()
    LINGER = auto()


sm = StateMachine()
sm.add(Phases.SETUP, Phases.SWITCH_LEVEL)
sm.add(Phases.SWITCH_LEVEL, Phases.COUNTDOWN, Phases.LINGER)
sm.add(Phases.COUNTDOWN, Phases.LOAD_LEVEL)
sm.add(Phases.LOAD_LEVEL, Phases.PLAY, Phases.LINGER)
sm.add(Phases.PLAY, Phases.YEAH, Phases.LINGER)
sm.add(Phases.YEAH, Phases.SWITCH_LEVEL)
sm.add(Phases.LINGER, None)


def setup_nova(space, grid):
    # space.clear()
    #
    def nova_object_from_rect(space, r):
        body = nova.RigidBody(type=nova.RigidBodyType.STATIC,
                              material=C.ZE_ELASTIC_MATERIAL,
                              position=nova.Vector2(*r.center))
        shape = nova.ShapeFactory.box(*r.size)

        body.add_shape(shape)

        nova_update_collision_filter(body, group=NovaCollisionGroup.OBSTACLES)
        nova_update_collision_filter(body, category=NovaCollisionGroup.OBSTACLES,
                                     mask=(NovaCollisionGroup.BALLS
                                           | NovaCollisionGroup.ENEMIES
                                           | NovaCollisionGroup.OBSTACLES
                                           | NovaCollisionGroup.PLAYER))

        space.add_rigidbody(body)
        eid = ecs.create_entity()
        ecs.add_component(eid, cs.Comp.NOVA_BODY, body)
        ecs.add_component(eid, cs.Comp.IS_WALL, True)

    # ground
    rect = pygame.Rect(0, 0, grid.width, 10).move_to(midtop=grid.midbottom)
    nova_object_from_rect(space, rect)

    # ceiling
    rect = pygame.Rect(0, 0, grid.width, 10).move_to(midbottom=grid.midtop)
    nova_object_from_rect(space, rect)

    # left side
    rect = pygame.Rect(0, 0, 10, grid.height).move_to(midright=grid.midleft)
    nova_object_from_rect(space, rect)

    # right side
    rect = pygame.Rect(0, 0, 10, grid.height).move_to(midleft=grid.midright)
    nova_object_from_rect(space, rect)

    return space


class State(_StateTemplate):
    def __init__(self, app):
        self.app = app
        self.crond = CronD()

        self.grid_playfield = GridLayout.from_cells(C.COLUMNS, C.ROWS, C.TILESIZE)
        self.grid_playfield.center = self.app.logical_rect.center

        self.grid_screen = GridLayout.from_cellsize(self.app.logical_rect, 16, 16)

        G.keys = pygame.key.get_pressed()
        G.mp = self.app.renderer.coordinates_from_window(pygame.mouse.get_pos())
        G.mb = pygame.mouse.get_pressed()

        self.max_balls = self.available_balls = C.BALL_NO_INITIAL
        self.max_balls = 4
        self.fire_cooldown = Cooldown(C.DEFAULT_SHOOT_COOLDOWN)
        self.ball_speed = C.BALL_SPEED_INITIAL
        self.balls_fired = 0

    def reset(self, *args, **kwargs):
        super().reset()
        setup_nova(G.space, self.grid_playfield)

        G.space.set_contact_callback(self.collision, nova.ContactEventType.ADDED)
        G.space.set_solver_callback(self.passthrough, nova.SolverEventType.PRESOLVE)

        self.walker = sm.walker()
        self.state = next(self.walker)

        self.it_levels = iter(sorted((C.ASSETS / 'levels').glob('*.lvl')))

        mk_playfield(self.grid_playfield)
        mk_cardstack(self.grid_screen(30, 18).center)
        mk_crosshair(G.mp)
        mk_player(C.PLAYER_INITIAL_POS, self.grid_playfield.canvas)
        # mk_aim(Entity.PLAYER, Entity.CROSSHAIR, eid=Entity.AIM)

        self.cd_march = Cooldown(C.MOB_MARCH_COOLDOWN)

    def restart(self, from_state, result):
        unpause_all_sounds()

    def dispatch_event(self, e):
        super().dispatch_event(e)

        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_x:  # FIXME: Debugging
                raise StateExit(0)
            if e.key == pygame.K_p:
                pause_all_sounds()
                self.app.push(Pause(self.app), StackPermissions.DRAW)

        v = vec2()
        if G.keys[pygame.K_w]: v += (0, -1)
        if G.keys[pygame.K_s]: v += (0, 1)
        if G.keys[pygame.K_a]: v += (-1, 0)
        if G.keys[pygame.K_d]: v += (1, 0)
        if glm.length(v): v = glm.normalize(v)
        ecs.update_component(Entity.PLAYER, cs.Comp.MOMENTUM, v * C.PLAYER_SPEED)

    def dispatch_state(self, dt):
        if self.app.is_stacked(self):
            return

        state_fn = {Phases.SETUP:        self.phase_setup,
                    Phases.SWITCH_LEVEL: self.phase_switch_level,
                    Phases.COUNTDOWN:    self.phase_countdown,
                    Phases.LOAD_LEVEL:   self.phase_load_level,
                    Phases.PLAY:         self.phase_play,
                    Phases.YEAH:         self.phase_yeah,
                    Phases.LINGER:       self.phase_linger}[self.state]
        state_fn(dt)

    def run_domains(self, dt):
        ecs.run_domain(ECSDomains.GLOBAL, mouse=G.mp)
        if not self.app.is_stacked(self):
            ecs.run_domain(ECSDomains.TIME_BASED)
        ecs.run_system(tcs.sys_catch_ball, cs.Comp.PRSA, cs.Comp.NOVA_BODY, cs.Comp.IS_BALL, player=Entity.PLAYER)
        ecs.run_domain(ECSDomains.DYNAMICS_MUTATORS)
        ecs.run_domain(ECSDomains.AIMING)
        ecs.run_system(tcs.sys_orbit_aim, cs.Comp.PRSA, cs.Comp.ORBIT_AIM)
        ecs.run_domain(ECSDomains.TRACKING, dt=dt)
        ecs.run_domain(ECSDomains.MOMENTUM_MUTATORS, dt=dt)
        if self.cd_march.cold():
            self.cd_march.reset(wrap=True)
            ecs.run_bulk_system(tcs.sys_bulk_march, cs.Comp.PRSA, cs.Comp.NOVA_BODY)
        ecs.run_domain(ECSDomains.LIFECYCLE)

    def update(self, dt):
        super().update(dt)

    def draw(self):
        renderer = self.app.renderer
        # debug_grid(renderer, self.grid_playfield)

        ecs.run_bulk_system(cs.sys_bulk_draw_sprites, cs.Comp.SPRITE, cs.Comp.PRSA, layered=True)
        ecs.run_system(tcs.sys_draw_circle, cs.Comp.PRSA, cs.Comp.CIRCLE, renderer=renderer)

        if G.opts.nova_debug:
            ecs.run_system(tcs.sys_draw_nova_aabb, cs.Comp.NOVA_BODY, renderer=renderer)
            ecs.run_system(tcs.sys_draw_nova_shape, cs.Comp.NOVA_BODY, renderer=renderer)

        self.draw_shot_preview()

        self.app.window.title = f'{self.app.title} - FPS: {self.app.current_fps:.3f}  Shots fired: {self.balls_fired}  Entities: {len(ecs.eidx)} cs.Components: {len(ecs.oidx)}'

    def draw_shot_preview(self):
        texture = CACHE['texture']['tilemap']
        srcrect = CACHE['atlas']['tilemap']['776']

        def ball_trail(v1, v2, t0, dt):
            distance = int((v2 - v1).len())
            for i, pos in enumerate(range(C.AIM_PREVIEW_STEP, distance, C.AIM_PREVIEW_STEP)):
                v = nv_move_towards(v1, v2, pos)

                dstrect = srcrect.move_to(center=v.to_tuple()).scale_by(0.25)

                bkp_alpha = texture.alpha
                texture.alpha = 255 * (1 - pygame.math.lerp(0, 1, t0 + i * dt))
                texture.draw(srcrect=srcrect, dstrect=dstrect)
                texture.alpha = bkp_alpha

        cf = CollisionFilter(enabled=True,
                             group=0,
                             category=NovaCollisionGroup.BALLS,
                             mask=(NovaCollisionGroup.ENEMIES
                                   | NovaCollisionGroup.OBSTACLES))

        pos1 = nova.Vector2(ecs.comp_of_eid(Entity.PLAYER, cs.Comp.PRSA).pos)
        pos2 = nova.Vector2(ecs.comp_of_eid(Entity.CROSSHAIR, cs.Comp.PRSA).pos)

        if pos1 == pos2: return
        direction = (pos2 - pos1).normalize()

        distance = total_distance = C.AIM_PREVIEW_LENGTH
        dt = 1 / (total_distance / 8)
        v1 = pos1
        v2 = pos1 + direction * distance

        # Repeat until distance is exhausted:
        #   1. Cast a ray
        #   2a. it misses, draw the ball trail and exit
        #   2b. It hits
        #   3. Draw the trail between the start and the hit point
        #   4. reduce the remaining distance by this segment's length
        #   6. The new start point is the hit point
        #   7. The new destination is the reflected trail with the length of the remaining distancae
        #
        # Ignore the travelled, t0, and dt shit, that's just to calculate the alpha
        while distance > 0:

            cast = G.space.cast_ray(v1, v2, 99, cf)

            travelled = total_distance - distance
            t0 = travelled / total_distance
            if not cast:
                ball_trail(v1, v2, t0, dt)
                break

            min_dist = float("inf")
            closest = None
            for hit in cast:
                dist = (hit.position - v1).len2()
                if dist < min_dist:
                    min_dist = dist
                    closest = hit

            v2 = closest.position
            normal = closest.normal
            actual_length = (v2 - v1).len()
            distance -= actual_length

            ball_trail(v1, v2, t0, dt)

            reflect = (v2 - v1).normalize().reflect(normal)

            v1 = v2 + normal * 0.01
            v2 = v1 + reflect * distance

    def phase_setup(self, dt):
        self.slotted_balls = [mk_ball_slot(self.grid_screen(i, 0).center)
                              for i in range(self.max_balls)]

        self.available_balls = self.max_balls

        self.state = next(self.walker)

    def phase_play(self, dt):
        if G.mb[0] and self.fire_cooldown.cold() and self.available_balls > 0:
            self.fire_cooldown.reset()
            self.fire_shot()

        no_actors = (len(ecs.eids_by_cids(cs.Comp.IS_MOB))
                     + len(ecs.eids_by_cids(cs.Comp.IS_LOOT)))

        if not self.crond.heap and no_actors == 0:
            print('Level finished')
            self.app.push(Message(self.app, 'Yeah!'), StackPermissions.ALL)

            self.state = next(self.walker)

    def phase_switch_level(self, dt):
        try:
            self.level_file = next(self.it_levels)
        except StopIteration:
            self.app.push(Message(self.app, 'You won!'), StackPermissions.DRUPDATE)
            self.state = self.walker.send(1)
        else:
            self.app.push(Countdown(self.app), StackPermissions.ALL)
            self.state = next(self.walker)

    def phase_load_level(self, dt):
        if not self.app.is_stacked(self):
            read_level(self.level_file, self.crond, self.grid_playfield)
            self.cd_march.reset()

            self.state = next(self.walker)

    def phase_countdown(self, dt):
        # Freeze player at start pos during countdown
        prsa, momentum = ecs.comps_of_eid(Entity.PLAYER, cs.Comp.PRSA,  cs.Comp.MOMENTUM)
        prsa.pos = vec2(C.PLAYER_INITIAL_POS)
        momentum.xy = (0, 0)

        if not self.app.is_stacked(self):
            self.state = next(self.walker)

    def phase_yeah(self, dt):
        if not self.app.is_stacked(self):
            self.state = next(self.walker)

    def phase_linger(self, dt):
        if not self.app.is_stacked(self):
            raise StateExit(0)

    def fire_shot(self):
        self.available_balls -= 1

        # Shade ball slot
        slot_prsa = ecs.comp_of_eid(self.slotted_balls[self.available_balls], cs.Comp.PRSA)
        slot_prsa.alpha = 128

        # Then launch...
        player_prsa = ecs.comp_of_eid(Entity.PLAYER, cs.Comp.PRSA)

        delta = G.mp - player_prsa.pos
        if glm.length(delta) == 0:
            return
        momentum = glm.normalize(delta) * C.BALL_SPEED_INITIAL

        # Also put the ball back into the pool.
        def cleanup_ballcount(eid):
            slot_prsa.alpha = 255
            self.available_balls += 1

        self.balls_fired += 1
        if choice((0, 1)):
            eid = mk_passthrough_ball(player_prsa.pos, momentum, eid=f'ball-{self.balls_fired}')
        else:
            eid = mk_ball(player_prsa.pos, momentum, eid=f'ball-{self.balls_fired}')
        add_followup(eid, cleanup_ballcount)

    def collision(self, space, event, user_arg):
        def primary_left_or_right(body_a, body_b, wanted):
            ba = body_a.collision_filter
            bb = body_b.collision_filter
            try:
                if ba == wanted:
                    return (ecs.eid_of_comp(body_a)[0], ecs.eid_of_comp(body_b)[0])
                else:
                    return (ecs.eid_of_comp(body_b)[0], ecs.eid_of_comp(body_a)[0])
            except IndexError:
                print(f'LEFT_OR_RIGHT {body_a=}  {body_b=}  {wanted=}')
                print('EIDX ' * 20)
                pprint(ecs.eidx)
                print('CIDX ' * 20)
                pprint(ecs.cidx)
                print('OIDX ' * 20)
                pprint(ecs.oidx)

        def collide_player_enemy(body_a, body_b):
            player, enemy = primary_left_or_right(body_a, body_b, NovaCollisionGroup.PLAYER)
            ...

            return True

        def collide_player_enemy_bullets(body_a, body_b):
            player, bullet = primary_left_or_right(body_a, body_b, NovaCollisionGroup.PLAYER)
            play_sound(CACHE['audio']['player-hit'])

            damage = ecs.comp_of_eid(bullet, cs.Comp.DAMAGE)
            health = max(0, ecs.comp_of_eid(player, cs.Comp.HEALTH) - damage)
            ecs.update_component(player, cs.Comp.HEALTH, health)

            return True

        def collide_player_upgrade(body_a, body_b):
            player, upgrade = primary_left_or_right(body_a, body_b, NovaCollisionGroup.PLAYER)
            play_sound(CACHE['audio']['pickup-upgrade'])

            ...

            return True

        def collide_ball_enemy(body_a, body_b):
            ball, enemy = primary_left_or_right(body_a, body_b, NovaCollisionGroup.PLAYER)

            damage = ecs.comp_of_eid(ball, cs.Comp.DAMAGE)
            health = max(0, ecs.comp_of_eid(enemy, cs.Comp.HEALTH) - damage)
            ecs.update_component(enemy, cs.Comp.HEALTH, health)

            if health > 0:
                sound = choice(('cry-of-pain', 'wilhelm-scream'))
                play_sound(CACHE['audio'][sound])
                mk_shaker(enemy)
            else:
                play_sound(CACHE['audio']['explosion'])
                ecs.add_component(enemy, cs.Comp.IS_KILLED, True)
                prsa = ecs.comp_of_eid(enemy, cs.Comp.PRSA)
                if random() < C.MOB_LOOT_DROP_CHANCE:
                    mk_loot_drop(prsa.pos, Entity.CARDSTACK, randint(7, 12))

            return False

        def collide_ball_obstacle(body_a, body_b):
            play_sound(CACHE['audio']['ball-wall'])

            cat_a = body_a.collision_filter.category
            ball = ecs.eid_of_comp(body_a if cat_a == NovaCollisionGroup.BALLS else body_b)[0]
            ecs.add_component(ball, cs.Comp.CATCHABLE, True)

            return True

        def collide_cardstack_loot(body_a, body_b):
            cards, loot = primary_left_or_right(body_a, body_b, NovaCollisionGroup.CARDSTACK)

            play_sound(CACHE['audio']['pickup-loot'])

            points = ecs.comp_of_eid(loot, cs.Comp.POINTS)
            self.score += points

            ecs.add_component(loot, cs.Comp.IS_KILLED, True)

            return True

        def nop(body_a, body_b):
            return True

        body_a = event.body_a
        body_b = event.body_b
        cat_a = body_a.collision_filter.category & ~NovaCollisionGroup.PASSTHROUGH
        cat_b = body_b.collision_filter.category & ~NovaCollisionGroup.PASSTHROUGH

        COLLISON_MAP = {
            NovaCollisionGroup.ENEMIES:                                      nop,
            NovaCollisionGroup.ENEMIES   | NovaCollisionGroup.OBSTACLES:     nop,
            NovaCollisionGroup.PLAYER    | NovaCollisionGroup.ENEMIES:       collide_player_enemy,
            NovaCollisionGroup.PLAYER    | NovaCollisionGroup.ENEMY_BULLETS: collide_player_enemy_bullets,
            NovaCollisionGroup.PLAYER    | NovaCollisionGroup.UPGRADES:      collide_player_upgrade,
            NovaCollisionGroup.BALLS     | NovaCollisionGroup.ENEMIES:       collide_ball_enemy,
            NovaCollisionGroup.BALLS     | NovaCollisionGroup.OBSTACLES:     collide_ball_obstacle,
            NovaCollisionGroup.CARDSTACK | NovaCollisionGroup.LOOT:          collide_cardstack_loot,
        }
        return COLLISON_MAP[cat_a | cat_b](body_a, body_b)

    def passthrough(self, space, pcp, user_arg):
        body_a = pcp.body_a
        body_b = pcp.body_b
        cat_a = body_a.collision_filter.category
        cat_b = body_b.collision_filter.category

        wanted = NovaCollisionGroup.BALLS | NovaCollisionGroup.ENEMIES
        have = cat_a | cat_b
        if wanted & have != wanted:
            return True
        if not (cat_a | cat_b) & NovaCollisionGroup.PASSTHROUGH:
            return True

        return False


Game = State
