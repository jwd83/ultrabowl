"""Input handling for Tecmo-style controls."""

import pygame
from dataclasses import dataclass


@dataclass
class InputState:
    """Current state of all inputs."""
    # Movement (D-pad / Arrow keys)
    move_up: bool = False
    move_down: bool = False
    move_left: bool = False
    move_right: bool = False

    # Action buttons
    action_a: bool = False  # Snap, cycle receiver, dive
    action_b: bool = False  # Throw, dive tackle, spin

    # Just pressed this frame (for single-press actions)
    action_a_pressed: bool = False
    action_b_pressed: bool = False

    # Modifiers
    turbo: bool = False  # Hold for speed burst


class InputHandler:
    """
    Tecmo Bowl-style control scheme:

    PRE-SNAP (Offense):
    - Arrow keys: Shift receiver routes / motion
    - A (Space): Snap the ball

    PLAY ACTIVE (Offense with ball):
    - Arrow keys: Move player
    - B (Shift): Throw to highlighted receiver
    - A+B (Space+Shift): Spin move
    - Turbo (Ctrl): Speed burst
    - Up+B or Down+B: Juke up/down

    PLAY ACTIVE (Offense, receiving):
    - Arrow keys: Control receiver
    - A (Space): Dive for catch
    """

    # Key bindings
    KEY_UP = pygame.K_UP
    KEY_DOWN = pygame.K_DOWN
    KEY_LEFT = pygame.K_LEFT
    KEY_RIGHT = pygame.K_RIGHT
    KEY_ACTION_A = pygame.K_SPACE
    KEY_ACTION_B = pygame.K_LSHIFT
    KEY_TURBO = pygame.K_LCTRL
    KEY_START = pygame.K_RETURN
    KEY_SELECT = pygame.K_ESCAPE

    def __init__(self):
        self.state = InputState()
        self._prev_a = False
        self._prev_b = False

    def update(self) -> None:
        """Update input state from keyboard."""
        keys = pygame.key.get_pressed()

        # Store previous for edge detection
        self._prev_a = self.state.action_a
        self._prev_b = self.state.action_b

        # Update current state
        self.state.move_up = keys[self.KEY_UP]
        self.state.move_down = keys[self.KEY_DOWN]
        self.state.move_left = keys[self.KEY_LEFT]
        self.state.move_right = keys[self.KEY_RIGHT]

        self.state.action_a = keys[self.KEY_ACTION_A]
        self.state.action_b = keys[self.KEY_ACTION_B]
        self.state.turbo = keys[self.KEY_TURBO]

        # Edge detection for single-press actions
        self.state.action_a_pressed = self.state.action_a and not self._prev_a
        self.state.action_b_pressed = self.state.action_b and not self._prev_b

    def get_movement_vector(self) -> tuple[float, float]:
        """Return normalized movement direction."""
        dx = 0.0
        dy = 0.0

        if self.state.move_left:
            dx -= 1.0
        if self.state.move_right:
            dx += 1.0
        if self.state.move_up:
            dy -= 1.0
        if self.state.move_down:
            dy += 1.0

        # Normalize diagonal movement
        if dx != 0 and dy != 0:
            factor = 0.7071  # 1/sqrt(2)
            dx *= factor
            dy *= factor

        return dx, dy
