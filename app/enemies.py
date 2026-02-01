# enemies.py
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple
import random

EMPTY = "_"

# Data-driven enemy definitions.
# Keep this dict simple now; you can add anim_period, death_frames, score, etc. later.
ENEMY_DEFS: Dict[str, Dict[str, Tuple[str, str]]] = {
    "P": {"frames": ("( - )", ") - (")},
    "Q": {"frames": (": • :", ":  •  :")},
    "R": {"frames": ("^_^", "_^_")},
}


def _max_sprite_width(defs: Dict[str, Dict[str, Tuple[str, str]]]) -> int:
    """Used to keep columns aligned even if some sprites are narrower (like R)."""
    return max(len(frame) for d in defs.values() for frame in d["frames"])


@dataclass
class Enemies:
    """
    A grid/formation of enemies that moves as a block.
    - grid contains symbols like "P", "Q", "R", "_" (EMPTY)
    - x, y are the top-left of the formation in arena character coordinates
    - animation is synchronized (all enemies flip frames together)
    - movement steps left/right, bounces, and drops 1 row when it hits a wall

    Rendering:
    - draw(buf) expects buf to be a list of rows, each row a list of characters.
      i.e. buf[yy][xx] = char
    """

    grid: List[List[str]]
    x: int = 0
    y: int = 0

    # Movement state: +1 means moving right, -1 means moving left
    direction: int = 1

    # Timers (seconds)
    anim_period: float = 0.23
    move_period: float = 0.37

    # Optional: tiny randomness so movement timing isn't perfectly countable.
    # Keep 0.0 to be fully deterministic.
    move_jitter: float = 0.0  # e.g. 0.03

    # Horizontal gap between sprites (in characters)
    gap_x: int = 2

    # Internal animation/movement timers
    _anim_timer: float = 0.0
    _move_timer: float = 0.0
    _anim_phase: int = 0

    # Precomputed for alignment
    _sprite_w: int = field(
        default_factory=lambda: _max_sprite_width(ENEMY_DEFS))

    def __post_init__(self) -> None:
        if not self.grid or not self.grid[0]:
            raise ValueError("Enemies.grid must be a non-empty 2D list")
        # Ensure rectangular
        width = len(self.grid[0])
        if any(len(row) != width for row in self.grid):
            raise ValueError(
                "Enemies.grid must be rectangular (all rows same length)")

    # ----- Dimensions / bounds -----

    @property
    def rows(self) -> int:
        return len(self.grid)

    @property
    def cols(self) -> int:
        return len(self.grid[0])

    def formation_size_chars(self) -> Tuple[int, int]:
        """(width_chars, height_chars) footprint of the entire formation."""
        width_chars = self.cols * self._sprite_w + (self.cols - 1) * self.gap_x
        # 1 text row per grid row (since sprites are 1-line tall)
        height_chars = self.rows
        return width_chars, height_chars

    # ----- Animation frames -----

    def get_frame(self, sym: str) -> str:
        """Return the current frame string for a given enemy symbol."""
        frames = ENEMY_DEFS[sym]["frames"]
        s = frames[self._anim_phase]
        # Center-pad narrower sprites so columns stay aligned
        if len(s) < self._sprite_w:
            s = s.center(self._sprite_w)
        return s

    # ----- Update / movement -----

    def update(self, dt: float, arena_w: int, arena_h: int) -> None:
        """
        Advance animation and movement timers by dt seconds.
        arena_w / arena_h are the character dimensions of the arena.
        """
        if dt <= 0:
            return

        # Animation: synchronized
        self._anim_timer += dt
        while self._anim_timer >= self.anim_period:
            self._anim_timer -= self.anim_period
            self._anim_phase ^= 1

        # Movement: step-based
        self._move_timer += dt
        while self._move_timer >= self.move_period:
            self._move_timer -= self.move_period
            self._step(arena_w, arena_h)

            # Optional jitter: slightly vary next step timing
            if self.move_jitter > 0:
                jitter = random.uniform(-self.move_jitter, self.move_jitter)
                # apply by nudging timer forward/back a bit (clamped)
                self._move_timer = max(0.0, self._move_timer + jitter)

    def _step(self, arena_w: int, arena_h: int) -> None:
        """One formation movement step."""
        form_w, form_h = self.formation_size_chars()

        next_x = self.x + self.direction
        hit_left = next_x < 0
        hit_right = next_x + form_w > arena_w

        if hit_left or hit_right:
            # Drop one row (down is +y in terminal coords)
            if self.y + 1 + form_h <= arena_h:
                self.y += 1
            # Reverse horizontal direction
            self.direction *= -1
        else:
            self.x = next_x

    # ----- Drawing -----

    def draw(self, buf: List[List[str]]) -> None:
        """
        Draw the formation into the buffer.

        buf is expected to be a height x width 2D list of characters.
        Coordinates:
          - (0,0) is top-left of buf
          - x increases to the right
          - y increases downward
        """
        if not buf or not buf[0]:
            return

        buf_h = len(buf)
        buf_w = len(buf[0])

        for r in range(self.rows):
            for c in range(self.cols):
                sym = self.grid[r][c]
                if sym == EMPTY:
                    continue
                if sym not in ENEMY_DEFS:
                    raise KeyError(f"Unknown enemy symbol: {sym!r}")

                frame = self.get_frame(sym)

                draw_x = self.x + c * (self._sprite_w + self.gap_x)
                draw_y = self.y + r

                if not (0 <= draw_y < buf_h):
                    continue

                for i, ch in enumerate(frame):
                    xx = draw_x + i
                    if 0 <= xx < buf_w:
                        buf[draw_y][xx] = ch

    # ----- Convenience helpers you may want soon -----

    def alive_positions(self) -> List[Tuple[int, int]]:
        """Grid positions (r, c) that currently contain an enemy."""
        out: List[Tuple[int, int]] = []
        for r, row in enumerate(self.grid):
            for c, sym in enumerate(row):
                if sym != EMPTY:
                    out.append((r, c))
        return out

    def count_alive(self) -> int:
        return sum(1 for row in self.grid for sym in row if sym != EMPTY)

    def kill_at(self, r: int, c: int) -> None:
        """Mark a grid cell as empty (placeholder for future death animations)."""
        if 0 <= r < self.rows and 0 <= c < self.cols:
            self.grid[r][c] = EMPTY
