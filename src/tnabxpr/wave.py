from functools import partial
from pathlib import Path

from ddframework.gridlayout import GridLayout
from pgcooldown import Cooldown, CronD

from tnabxpr.launchers import mk_mob_drop


def read_level(fname: str | Path, crond: CronD, playfield: GridLayout):
    with open(fname) as f:
        commands = f.readlines()

    t0 = 0.0
    for line_no, line in enumerate(commands, start=1):
        line = line.strip()

        if line.startswith('#'): continue
        if len(line) == 0: continue

        dt, cmd = line.split(maxsplit=1)
        dt = float(dt)

        match cmd.split():
            case '#':
                pass

            case ['at']:
                t0 = dt

            case ['mobrow', x, y, w, 'march', march_delay]:
                x, y, w = int(x), int(y), int(w)
                march_delay = float(march_delay) - dt

                def callback(pos, march_delay):
                    mk_mob_drop(pos)

                for i in range(w):
                    pos = playfield(x + i, y).center
                    crond.add(Cooldown(t0 + dt), partial(callback, pos, march_delay))

            case _:
                raise RuntimeError(f'{fname}:{line_no}: Unknown command {cmd}')
