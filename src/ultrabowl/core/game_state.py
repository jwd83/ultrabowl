"""Football game state management."""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional


class Quarter(Enum):
    FIRST = 1
    SECOND = 2
    THIRD = 3
    FOURTH = 4
    OT = 5


class PlayType(Enum):
    NORMAL = auto()
    KICKOFF = auto()
    PUNT = auto()
    FIELD_GOAL = auto()
    EXTRA_POINT = auto()
    TWO_POINT = auto()


class PlayResult(Enum):
    IN_PROGRESS = auto()
    TACKLE = auto()
    OUT_OF_BOUNDS = auto()
    TOUCHDOWN = auto()
    INCOMPLETE = auto()
    INTERCEPTION = auto()
    FUMBLE = auto()
    SAFETY = auto()
    FIELD_GOAL_GOOD = auto()
    FIELD_GOAL_MISS = auto()


@dataclass
class TeamData:
    """Team definition with colors and plays."""
    name: str
    abbreviation: str
    primary_color: tuple[int, int, int]
    secondary_color: tuple[int, int, int]
    plays: list[str] = field(default_factory=list)


@dataclass
class GameState:
    """Complete football game state."""

    # Teams
    home_team: Optional[TeamData] = None
    away_team: Optional[TeamData] = None

    # Score
    home_score: int = 0
    away_score: int = 0

    # Clock
    quarter: Quarter = Quarter.FIRST
    time_remaining: float = 180.0  # 3:00 per quarter (arcade style)
    play_clock: float = 40.0
    clock_running: bool = False

    # Field position (0 = own goal line, 100 = opponent's goal line)
    ball_position: int = 20
    direction: int = 1  # 1 = going right, -1 = going left

    # Down and distance
    down: int = 1
    yards_to_go: int = 10
    line_of_scrimmage: int = 20
    first_down_marker: int = 30

    # Play state
    play_type: PlayType = PlayType.KICKOFF
    possession: str = "home"  # "home" or "away"

    # Selected plays
    offensive_play: Optional[str] = None
    defensive_play: Optional[str] = None

    def reset_downs(self) -> None:
        """Reset to first and 10."""
        self.down = 1
        self.yards_to_go = 10
        self.line_of_scrimmage = self.ball_position
        self.first_down_marker = min(self.ball_position + 10, 100)

    def advance_down(self, yards_gained: int) -> PlayResult:
        """Process yards gained, return play result."""
        self.ball_position += yards_gained

        # Check for touchdown
        if self.ball_position >= 100:
            self.ball_position = 100
            return PlayResult.TOUCHDOWN

        # Check for safety
        if self.ball_position <= 0:
            self.ball_position = 0
            return PlayResult.SAFETY

        # Check for first down
        if self.ball_position >= self.first_down_marker:
            self.reset_downs()
            return PlayResult.TACKLE

        # Advance down
        self.down += 1
        self.yards_to_go = self.first_down_marker - self.ball_position

        # Turnover on downs
        if self.down > 4:
            self.turnover()

        return PlayResult.TACKLE

    def turnover(self) -> None:
        """Handle change of possession."""
        self.possession = "away" if self.possession == "home" else "home"
        self.direction *= -1
        self.ball_position = 100 - self.ball_position
        self.reset_downs()

    def add_score(self, team: str, points: int) -> None:
        """Add points to team score."""
        if team == "home":
            self.home_score += points
        else:
            self.away_score += points

    def setup_kickoff(self, kicking_team: str) -> None:
        """Set up for kickoff."""
        self.play_type = PlayType.KICKOFF
        self.possession = "away" if kicking_team == "home" else "home"
        self.ball_position = 25  # Touchback position
        self.direction = 1 if self.possession == "home" else -1
        self.reset_downs()

    def setup_after_score(self, scoring_team: str) -> None:
        """Set up kickoff after a score."""
        # Other team kicks off
        kicking_team = "away" if scoring_team == "home" else "home"
        self.setup_kickoff(kicking_team)
