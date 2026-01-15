"""Base player entity with Tecmo-style physics and controls."""

import random
import pygame
from enum import Enum, auto
from dataclasses import dataclass

from ultrabowl.constants import (
    PLAYER_BODY_WIDTH, PLAYER_BODY_HEIGHT, PLAYER_HEAD_RADIUS,
    PLAYER_BASE_SPEED, PLAYER_ACCELERATION, PLAYER_FRICTION,
    DIVE_COOLDOWN, SPIN_COOLDOWN, JUKE_COOLDOWN
)


class PlayerPosition(Enum):
    """Football positions."""
    QB = auto()
    RB = auto()
    WR = auto()
    TE = auto()
    OL = auto()
    DL = auto()
    LB = auto()
    CB = auto()
    S = auto()


class PlayerState(Enum):
    """Player action states."""
    IDLE = auto()
    RUNNING = auto()
    BLOCKING = auto()
    ROUTE_RUNNING = auto()
    PASS_RUSHING = auto()
    COVERAGE = auto()
    TACKLING = auto()
    DIVING = auto()
    SPINNING = auto()
    JUKING = auto()
    TACKLED = auto()
    WRESTLING = auto()


@dataclass
class PlayerStats:
    """Player statistics (1-99 scale)."""
    speed: int = 50
    strength: int = 50
    agility: int = 50
    tackling: int = 50
    catching: int = 50


class Player(pygame.sprite.Sprite):
    """Base player entity with Tecmo-style physics and controls."""

    def __init__(
        self,
        x: float,
        y: float,
        position: PlayerPosition,
        team_color: tuple[int, int, int],
        stats: PlayerStats | None = None
    ):
        super().__init__()

        self.position = position
        self.team_color = team_color
        self.stats = stats or PlayerStats()

        # Physics
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.max_speed = PLAYER_BASE_SPEED + (self.stats.speed * 2)
        self.acceleration = PLAYER_ACCELERATION
        self.friction = PLAYER_FRICTION

        # State
        self.state = PlayerState.IDLE
        self.has_ball = False
        self.is_controlled = False
        self.facing_right = True

        # Action cooldowns
        self.dive_cooldown = 0.0
        self.spin_cooldown = 0.0
        self.juke_cooldown = 0.0

        # Dive state
        self.dive_timer = 0.0
        self.is_diving = False

        # Create visual representation
        self._create_surface()
        self.rect = self.image.get_rect(center=(int(x), int(y)))

    def _create_surface(self) -> None:
        """Create colored shape representation."""
        width = PLAYER_BODY_WIDTH + 4
        height = PLAYER_BODY_HEIGHT + PLAYER_HEAD_RADIUS * 2 + 4

        self.image = pygame.Surface((width, height), pygame.SRCALPHA)

        # Body (rectangle)
        body_rect = pygame.Rect(
            2, PLAYER_HEAD_RADIUS * 2,
            PLAYER_BODY_WIDTH, PLAYER_BODY_HEIGHT
        )
        pygame.draw.rect(self.image, self.team_color, body_rect)
        pygame.draw.rect(self.image, (0, 0, 0), body_rect, 2)

        # Head (circle) - skin tone
        head_center = (width // 2, PLAYER_HEAD_RADIUS + 2)
        pygame.draw.circle(self.image, (255, 220, 180), head_center, PLAYER_HEAD_RADIUS)
        pygame.draw.circle(self.image, (0, 0, 0), head_center, PLAYER_HEAD_RADIUS, 2)

    def update(self, dt: float) -> None:
        """Update player physics and state."""
        # Update cooldowns
        self.dive_cooldown = max(0, self.dive_cooldown - dt)
        self.spin_cooldown = max(0, self.spin_cooldown - dt)
        self.juke_cooldown = max(0, self.juke_cooldown - dt)

        # Update dive timer
        if self.is_diving:
            self.dive_timer -= dt
            if self.dive_timer <= 0:
                self.is_diving = False
                self.state = PlayerState.IDLE

        # Apply friction
        self.vx *= self.friction
        self.vy *= self.friction

        # Clamp velocity
        speed = (self.vx**2 + self.vy**2) ** 0.5
        if speed > self.max_speed:
            scale = self.max_speed / speed
            self.vx *= scale
            self.vy *= scale

        # Stop if very slow
        if abs(self.vx) < 1:
            self.vx = 0
        if abs(self.vy) < 1:
            self.vy = 0

        # Update position
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Update facing direction
        if abs(self.vx) > 10:
            self.facing_right = self.vx > 0

        # Update rect for collision
        self.rect.center = (int(self.x), int(self.y))

    def move(self, dx: float, dy: float) -> None:
        """Apply acceleration in direction."""
        if self.is_diving or self.state in (PlayerState.TACKLED, PlayerState.WRESTLING):
            return
        self.vx += dx * self.acceleration
        self.vy += dy * self.acceleration
        if dx != 0 or dy != 0:
            self.state = PlayerState.RUNNING

    def dive(self) -> bool:
        """Attempt diving tackle or dive for extra yards."""
        if self.dive_cooldown > 0 or self.is_diving:
            return False

        self.state = PlayerState.DIVING
        self.is_diving = True
        self.dive_timer = 0.3  # Dive lasts 0.3 seconds
        self.dive_cooldown = DIVE_COOLDOWN

        # Burst forward in facing direction
        burst = 200
        self.vx += burst if self.facing_right else -burst

        return True

    def spin(self) -> bool:
        """Attempt spin move (ball carrier only)."""
        if self.spin_cooldown > 0 or not self.has_ball or self.is_diving:
            return False

        # Success based on agility stat
        if random.randint(1, 100) > self.stats.agility + 20:
            return False

        self.state = PlayerState.SPINNING
        self.spin_cooldown = SPIN_COOLDOWN

        # Quick lateral movement
        self.vy += 150 if random.random() > 0.5 else -150

        return True

    def juke(self, direction: int) -> bool:
        """Attempt juke move. direction: -1 = up, 1 = down."""
        if self.juke_cooldown > 0 or not self.has_ball or self.is_diving:
            return False

        self.state = PlayerState.JUKING
        self.juke_cooldown = JUKE_COOLDOWN

        # Quick lateral burst
        self.vy += direction * 150

        return True

    def get_tackled(self) -> None:
        """Handle being tackled."""
        self.state = PlayerState.TACKLED
        self.vx = 0
        self.vy = 0
        self.has_ball = False
