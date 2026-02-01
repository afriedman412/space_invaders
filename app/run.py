# main.py
from __future__ import annotations

import time
import curses

from .enemies import Enemies
from .player import Player, PlayerSpace
from .arena import Arena


def run(stdscr) -> None:
    curses.curs_set(0)
    stdscr.nodelay(True)   # non-blocking input
    stdscr.keypad(True)    # decode arrows

    grid = [
        ["P", "P", "_", "Q", "Q"],
        ["_", "R", "R", "R", "_"],
        ["Q", "Q", "_", "P", "P"],
    ]

    enemies = Enemies(
        grid=grid,
        x=0,
        y=0,
        anim_period=0.23,
        move_period=0.37,
        move_jitter=0.0,
        gap_x=2,
    )

    inner_w, inner_h = 60, 18
    player = Player(sprite="__=^=__")
    player_space = PlayerSpace(arena_w=inner_w, arena_h=inner_h, player=player)

    arena = Arena(inner_w=inner_w, inner_h=inner_h,
                  enemies=enemies, player_space=player_space)

    target_fps = 30.0
    frame_dt = 1.0 / target_fps
    last = time.perf_counter()

    while arena.running:
        now = time.perf_counter()
        dt = now - last
        last = now

        key = stdscr.getch()
        if key != -1:
            if key in (ord("q"), ord("Q")):
                arena.running = False
            elif key in (curses.KEY_LEFT, ord("a")):
                arena.player_space.move_left()
            elif key in (curses.KEY_RIGHT, ord("d")):
                arena.player_space.move_right()

        arena.update(dt)

        lines = arena.compose_frame_lines()
        stdscr.erase()
        for y, line in enumerate(lines):
            try:
                stdscr.addstr(y, 0, line)
            except curses.error:
                pass
        stdscr.refresh()

        time.sleep(frame_dt)
