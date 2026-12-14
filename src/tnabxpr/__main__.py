import argparse
import sys

from importlib import import_module
from importlib.resources import files
from operator import itemgetter
from pkgutil import iter_modules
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
import tnabxpr.states

from tnabxpr.utils import load_spritesheet, load_texture

cs.register(star_import=True)
cs.dynamics.use_radians = False


def find_modules(path, prefix=''):
    for sub in sorted(iter_modules([path], prefix=prefix), key=itemgetter(2, 1)):
        if sub.name in {'basestate', 'statetemplate'}: continue

        if sub.ispkg:
            new_path = path / sub.name
            new_pfx = f'{prefix}.{sub.name}' if prefix else f'{sub.name}.'
            yield from find_modules(new_path, new_pfx)
        else:
            yield sub.name


def main():
    if environ.get('XDG_SESSION_TYPE', '') == 'wayland':
        environ['SDL_VIDEODRIVER'] = 'wayland'

    cmdline = argparse.ArgumentParser(description=C.TITLE)
    g = cmdline.add_mutually_exclusive_group()
    g.add_argument('-a', '--audio-on', action='store_true', help='Enable audo (rergardless of configuration)')
    g.add_argument('-A', '--audio-off', action='store_true', help='Disable audo (rergardless of configuration)')
    g = cmdline.add_mutually_exclusive_group()
    g.add_argument('-f', '--fullscreen', action='store_true', help='Run fullscreen (rergardless of configuration)')
    g.add_argument('-w', '--windowed', action='store_true', help='Run in window (rergardless of configuration)')
    cmdline.add_argument('-L', '--list-states', action='store_true', help='List of available states')
    cmdline.add_argument('-s', '--state', type=str, help='Launch directly into the given state (list with -L)')
    cmdline.add_argument('-n', '--nova-debug', action='store_true', help='Add bounding boxes and shape vis for nova objects')
    G.opts = cmdline.parse_args(sys.argv[1:])

    if G.opts.list_states:
        print('\nAvailable states:')
        for mod in find_modules(files('tnabxpr.states')):
            print(f'    {mod}')

        raise SystemExit

    soundpool.enabled = C.AUDIO_ENABLE
    if G.opts.audio_on: soundpool.enabled = True
    elif G.opts.audio_off: soundpool.enabled = False

    fullscreen = C.FULLSCREEN
    if G.opts.fullscreen: fullscreen = True
    elif G.opts.windowed: fullscreen = False

    # Setup environment ------------------------------------------------
    pygame.init()

    w = pygame.Window(size=C.WINDOW.size,
                      position=pygame.WINDOWPOS_CENTERED,
                      mouse_grabbed=True,
                      mouse_focus=True,
                      fullscreen=fullscreen)

    app = App(C.TITLE, window=w, resolution=C.SCREEN.size, fps=C.FPS, bgcolor=C.COLORS.background)

    pygame.mouse.set_visible(True)
    pygame.mouse.set_relative_mode(True)

    G.renderer = app.renderer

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
    if G.opts.state:
        state = import_module(f'tnabxpr.states.{G.opts.state}')

        sm = StateMachine()
        sm.add(state.State(app), None, None)

        walker = sm.walker()
    else:
        states = {
            'selfcheck':    tnabxpr.states.SelfCheck(app),
            'splash':       tnabxpr.states.Splash(app),
            'title':        tnabxpr.states.Title(app),
            'instructions': tnabxpr.states.Instructions(app),
            'game':         tnabxpr.states.Game(app),
            'highscores':   tnabxpr.states.Highscores(app),
        }

        sm = StateMachine()
        sm.add(states['selfcheck'],    states['splash'])
        sm.add(states['splash'],       states['title'],        states['game'])
        sm.add(states['title'],        states['instructions'], states['game'])
        sm.add(states['instructions'], states['highscores'],   states['game'])
        sm.add(states['highscores'],   states['title'],        states['game'])
        sm.add(states['game'],         states['highscores'])

        walker = sm.walker()

    app.run(walker)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
