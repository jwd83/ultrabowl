"""Team definitions."""

from ultrabowl.core.game_state import TeamData

# Default plays for all teams
DEFAULT_PLAYS = ["HB Dive", "HB Sweep", "Pass Short", "Pass Deep"]

TEAMS = [
    TeamData("New York", "NYG", (0, 87, 183), (163, 13, 42), DEFAULT_PLAYS.copy()),
    TeamData("San Francisco", "SF", (170, 0, 0), (173, 153, 93), DEFAULT_PLAYS.copy()),
    TeamData("Chicago", "CHI", (11, 22, 42), (200, 56, 3), DEFAULT_PLAYS.copy()),
    TeamData("Dallas", "DAL", (0, 34, 68), (134, 147, 151), DEFAULT_PLAYS.copy()),
    TeamData("Miami", "MIA", (0, 142, 151), (252, 76, 2), DEFAULT_PLAYS.copy()),
    TeamData("Denver", "DEN", (251, 79, 20), (0, 34, 68), DEFAULT_PLAYS.copy()),
    TeamData("Seattle", "SEA", (0, 34, 68), (105, 190, 40), DEFAULT_PLAYS.copy()),
    TeamData("Cleveland", "CLE", (49, 29, 0), (255, 60, 0), DEFAULT_PLAYS.copy()),
    TeamData("Los Angeles", "LA", (0, 53, 148), (255, 209, 0), DEFAULT_PLAYS.copy()),
    TeamData("Indianapolis", "IND", (0, 44, 95), (255, 255, 255), DEFAULT_PLAYS.copy()),
    TeamData("Minnesota", "MIN", (79, 38, 131), (255, 198, 47), DEFAULT_PLAYS.copy()),
    TeamData("Washington", "WAS", (63, 16, 16), (255, 182, 18), DEFAULT_PLAYS.copy()),
]
