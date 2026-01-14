"""Play definitions."""

from dataclasses import dataclass
from typing import List, Tuple, Dict


@dataclass
class RoutePoint:
    """A waypoint in a receiver's route (offsets from start position)."""
    dx: float  # X offset from starting position
    dy: float  # Y offset from starting position


@dataclass
class PlayDefinition:
    """Definition of an offensive play."""
    name: str
    play_type: str  # "run" or "pass"
    description: str
    # Routes for eligible receivers (RB, WR1, WR2, TE)
    routes: Dict[str, List[Tuple[float, float]]]  # Position -> list of (dx, dy) waypoints
    blocking_scheme: str  # "run_left", "run_right", "pass_pro"


OFFENSIVE_PLAYS: Dict[str, PlayDefinition] = {
    "HB Dive": PlayDefinition(
        name="HB Dive",
        play_type="run",
        description="Halfback runs straight up the middle",
        routes={
            "RB": [(60, 0), (200, 0)],
            "WR1": [(50, 0)],  # Quick block
            "WR2": [(50, 0)],
        },
        blocking_scheme="run_right"
    ),
    "HB Sweep": PlayDefinition(
        name="HB Sweep",
        play_type="run",
        description="Halfback sweeps around the left side",
        routes={
            "RB": [(0, -100), (150, -100), (250, 0)],
            "WR1": [(30, -30)],
            "WR2": [(30, 30)],
        },
        blocking_scheme="run_left"
    ),
    "Pass Short": PlayDefinition(
        name="Pass Short",
        play_type="pass",
        description="Short passing routes - out and slant",
        routes={
            "WR1": [(100, 0), (100, 60)],   # Out route
            "WR2": [(80, 0), (80, -50)],    # Slant
            "RB": [(40, -40)],              # Checkdown
        },
        blocking_scheme="pass_pro"
    ),
    "Pass Deep": PlayDefinition(
        name="Pass Deep",
        play_type="pass",
        description="Deep passing routes - go and post",
        routes={
            "WR1": [(250, 0)],              # Go route (streak)
            "WR2": [(120, 0), (180, 80)],   # Post route
            "RB": [(30, 30)],               # Flat route
        },
        blocking_scheme="pass_pro"
    ),
}


@dataclass
class DefensivePlayDefinition:
    """Definition of a defensive play."""
    name: str
    coverage_type: str  # "zone" or "man"
    blitz: bool
    description: str


DEFENSIVE_PLAYS: Dict[str, DefensivePlayDefinition] = {
    "4-3 Zone": DefensivePlayDefinition(
        name="4-3 Zone",
        coverage_type="zone",
        blitz=False,
        description="Standard zone coverage"
    ),
    "4-3 Man": DefensivePlayDefinition(
        name="4-3 Man",
        coverage_type="man",
        blitz=False,
        description="Man-to-man coverage"
    ),
    "Blitz": DefensivePlayDefinition(
        name="Blitz",
        coverage_type="man",
        blitz=True,
        description="Linebacker blitz with man coverage"
    ),
    "Prevent": DefensivePlayDefinition(
        name="Prevent",
        coverage_type="zone",
        blitz=False,
        description="Deep zone to prevent big plays"
    ),
}
