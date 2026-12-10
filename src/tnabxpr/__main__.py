import argparse
import sys

from importlib import import_module
from importlib.resources import files
from os import environ

import nova
import pygame
import tinyecs.compsys as cs

from ddframework import soundpool  # sufficient to import, will set up channels

from ddframework.app import App
from ddframework.statemachine import StateMachine
from ddframework.cache import cache as CACHE

import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.states import SelfCheck, Splash, Title, Instructions, Game, Highscores
from tnabxpr.utils import load_spritesheet, load_texture

cs.register(star_import=True)
cs.dynamics.use_radians = False


def main():
    if environ.get('XDG_SESSION_TYPE', '') == 'wayland':
        environ['SDL_VIDEODRIVER'] = 'wayland'

    cmdline = argparse.ArgumentParser(description=C.TITLE)
    cmdline.add_argument('-L', '--list-labs', action='store_true', help='List of available states')
    cmdline.add_argument('-g', '--game', action='store_true', help='Launch directly into the game')
    cmdline.add_argument('-l', '--lab', type=str, help='Launch directly into a lab state')
    cmdline.add_argument('-m', '--mute', action='store_true', help='Disable audio output')
    cmdline.add_argument('-s', '--state', type=str, help='Launch directly into the given state')
    cmdline.add_argument('-w', '--window', action='store_true', help='Run in windowed mode')
    opts = cmdline.parse_args(sys.argv[1:])

    if opts.list_labs:
        print('\n'.join([mod.stem
                         for mod in sorted(files('tnabxpr.states.labs').iterdir())
                         if mod.stem not in {'__init__', '__pycache__'}]))
        return

    soundpool.enabled = C.AUDIO_ENABLE if not opts.mute else opts.mute

    # Setup environment ------------------------------------------------
    pygame.init()

    fullscreen = C.FULLSCREEN if not opts.window else False
    w = pygame.Window(size=C.WINDOW.size, position=pygame.WINDOWPOS_CENTERED, mouse_grabbed=True, mouse_focus=True, fullscreen=fullscreen)

    app = App(C.TITLE, window=w, resolution=C.SCREEN.size, fps=C.FPS, bgcolor=C.COLORS.background)

    pygame.mouse.set_visible(False)

    G.renderer = app.renderer

    G.mb = pygame.mouse.get_pressed()
    G.mp = pygame.mouse.get_pos()
    G.keys = pygame.key.get_pressed()

    G.space = nova.Space()
    G.space.gravity = nova.Vector2()

    # Slurp assets -----------------------------------------------------
    fname = C.ASSETS / 'tileset_legacy.png'
    name = fname.stem
    CACHE['texture'][name], CACHE['atlas'][name] = load_spritesheet(fname, app.renderer, 16, 17, colorkey='black')

    fname = C.ASSETS / 'tilemap.png'
    name = fname.stem
    CACHE['texture'][name], CACHE['atlas'][name] = load_spritesheet(fname, app.renderer, 16, 17, colorkey='black')

    fname = C.ASSETS / 'dickerdackel.png'
    name = fname.stem
    CACHE['texture'][name], CACHE['atlas'][name] = load_texture(fname, app.renderer)

    fname = C.ASSETS / 'pygame-ce-logo.webp'
    name = fname.stem
    CACHE['texture'][name], CACHE['atlas'][name] = load_texture(fname, app.renderer)

    for fname in (C.ASSETS / 'audio').glob('*.ogg'):
        CACHE['audio'][fname.stem] = pygame.mixer.Sound(fname)
        CACHE['audio'][fname.stem].set_volume(0.1)

    for k, v in CACHE['audio'].items():
        if k.startswith('marching') or k in {'honk'}:
            v.set_volume(0.3)

    # Setup states and kick off ----------------------------------------
    if opts.lab:
        lab = import_module(f'tnabxpr.states.labs.{opts.lab}')

        sm = StateMachine()
        sm.add(lab.State(app), None)

        walker = sm.walker()
    else:
        states = {
            'selfcheck': SelfCheck(app),
            'splash': Splash(app),
            'title': Title(app),
            'instructions': Instructions(app),
            'game': Game(app),
            'highscores': Highscores(app),
        }

        sm = StateMachine()
        sm.add(states['selfcheck'], states['splash'])
        sm.add(states['splash'], states['title'], states['game'])
        sm.add(states['title'], states['instructions'], states['game'])
        sm.add(states['instructions'], states['highscores'], states['game'])
        sm.add(states['highscores'], states['title'], states['game'])
        sm.add(states['game'], states['highscores'])

        if opts.state is not None:
            walker = sm.walker(states[opts.state])
        elif opts.game:
            walker = sm.walker(states['game'])
        else:
            walker = sm.walker()

    app.run(walker)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
