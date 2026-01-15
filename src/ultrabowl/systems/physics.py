"""Physics system for movement, collision, and tackling."""

import random
from typing import List, Tuple, Optional, Dict, Set
from dataclasses import dataclass, field

from ultrabowl.entities.player import Player, PlayerState
from ultrabowl.entities.defensive_player import DefensivePlayer
from ultrabowl.constants import (
    FIELD_LEFT, FIELD_RIGHT, FIELD_TOP, FIELD_BOTTOM,
    LEFT_ENDZONE_X, RIGHT_ENDZONE_X,
    TACKLE_DISTANCE, CATCH_RADIUS
)


@dataclass
class Engagement:
    """Represents a battle between opposing players."""
    offense_players: Set[Player] = field(default_factory=set)
    defense_players: Set[Player] = field(default_factory=set)
    center_x: float = 0.0
    center_y: float = 0.0
    wrestling_timer: float = 0.0
    is_wrestling: bool = False


class PhysicsSystem:
    """Handles movement, collision, and tackling."""

    ENGAGEMENT_DISTANCE = 35  # Distance to be considered engaged
    ENGAGEMENT_EVAL_INTERVAL = 0.33  # Seconds between battle evaluations
    WRESTLING_MIN_TIME = 0.5  # Minimum wrestling duration
    WRESTLING_MAX_TIME = 2.0  # Maximum wrestling duration

    def __init__(self):
        self.tackle_distance = TACKLE_DISTANCE
        self.catch_radius = CATCH_RADIUS
        self.engagement_timer = 0.0
        self.engagements: List[Engagement] = []
        # Track which players are currently engaged
        self.engaged_players: Set[Player] = set()
        # Track active wrestling engagements separately
        self.active_wrestling: Dict[int, Engagement] = {}

    def update(self, players: List[Player], dt: float) -> None:
        """Update all player physics and clamp to field boundaries."""
        for player in players:
            player.update(dt)

            # Clamp to field boundaries (with small margin)
            margin = 15
            player.x = max(FIELD_LEFT + margin, min(FIELD_RIGHT - margin, player.x))
            player.y = max(FIELD_TOP + margin, min(FIELD_BOTTOM - margin, player.y))
            player.rect.center = (int(player.x), int(player.y))

    def process_engagements(
        self,
        offense: List[Player],
        defense: List[Player],
        ball_carrier: Optional[Player],
        dt: float
    ) -> None:
        """Process all player engagements/battles."""
        self.engagement_timer += dt

        # Update active wrestling timers first
        self._update_wrestling(dt)

        # Find all current engagements
        self._find_engagements(offense, defense, ball_carrier)

        # Start wrestling for new engagements
        self._start_wrestling_for_new_engagements()

        # Apply engagement physics (stop players from moving through each other)
        self._apply_engagement_physics(dt)

        # Evaluate battles periodically
        if self.engagement_timer >= self.ENGAGEMENT_EVAL_INTERVAL:
            self.engagement_timer = 0.0
            self._evaluate_battles()

    def _find_engagements(
        self,
        offense: List[Player],
        defense: List[Player],
        ball_carrier: Optional[Player]
    ) -> None:
        """Find all engagements between offense and defense."""
        self.engagements.clear()
        self.engaged_players.clear()

        # Track which players we've already assigned to engagements
        assigned_offense: Set[Player] = set()
        assigned_defense: Set[Player] = set()

        # Find all colliding pairs first
        collisions: List[Tuple[Player, Player]] = []
        for off_player in offense:
            if off_player.state == PlayerState.TACKLED:
                continue
            # Ball carrier doesn't get engaged (they get tackled instead)
            if off_player == ball_carrier:
                continue

            for def_player in defense:
                if def_player.state == PlayerState.TACKLED:
                    continue

                dist = self.get_distance(off_player, def_player)
                if dist < self.ENGAGEMENT_DISTANCE:
                    collisions.append((off_player, def_player))

        # Group collisions into engagements (players near each other join same engagement)
        for off_player, def_player in collisions:
            # Check if either player is already in an engagement
            found_engagement = None
            for eng in self.engagements:
                # If either player is already in this engagement, or close to engagement center
                if off_player in eng.offense_players or def_player in eng.defense_players:
                    found_engagement = eng
                    break
                # Check if close to existing engagement
                eng_dist_off = ((off_player.x - eng.center_x)**2 + (off_player.y - eng.center_y)**2)**0.5
                eng_dist_def = ((def_player.x - eng.center_x)**2 + (def_player.y - eng.center_y)**2)**0.5
                if eng_dist_off < 50 or eng_dist_def < 50:
                    found_engagement = eng
                    break

            if found_engagement:
                # Add to existing engagement
                found_engagement.offense_players.add(off_player)
                found_engagement.defense_players.add(def_player)
                # Update center
                all_players = list(found_engagement.offense_players) + list(found_engagement.defense_players)
                found_engagement.center_x = sum(p.x for p in all_players) / len(all_players)
                found_engagement.center_y = sum(p.y for p in all_players) / len(all_players)
            else:
                # Create new engagement
                eng = Engagement(
                    offense_players={off_player},
                    defense_players={def_player},
                    center_x=(off_player.x + def_player.x) / 2,
                    center_y=(off_player.y + def_player.y) / 2
                )
                self.engagements.append(eng)

            assigned_offense.add(off_player)
            assigned_defense.add(def_player)

        # Track all engaged players
        for eng in self.engagements:
            self.engaged_players.update(eng.offense_players)
            self.engaged_players.update(eng.defense_players)

    def _update_wrestling(self, dt: float) -> None:
        """Update wrestling timers and release players when done."""
        finished_ids = []
        for eng_id, eng in self.active_wrestling.items():
            eng.wrestling_timer -= dt
            if eng.wrestling_timer <= 0:
                # Wrestling finished - release players
                for player in eng.offense_players:
                    if player.state == PlayerState.WRESTLING:
                        player.state = PlayerState.IDLE
                for player in eng.defense_players:
                    if player.state == PlayerState.WRESTLING:
                        player.state = PlayerState.IDLE
                eng.is_wrestling = False
                finished_ids.append(eng_id)

        for eng_id in finished_ids:
            del self.active_wrestling[eng_id]

    def _start_wrestling_for_new_engagements(self) -> None:
        """Start wrestling for newly collided players."""
        for eng in self.engagements:
            if eng.is_wrestling:
                continue

            # Check if any players in this engagement are already wrestling
            already_wrestling = False
            for player in eng.offense_players | eng.defense_players:
                if player.state == PlayerState.WRESTLING:
                    already_wrestling = True
                    break

            if already_wrestling:
                continue

            # Start new wrestling engagement
            eng.is_wrestling = True
            eng.wrestling_timer = random.uniform(
                self.WRESTLING_MIN_TIME,
                self.WRESTLING_MAX_TIME
            )

            # Set all players to wrestling state and stop them
            for player in eng.offense_players:
                player.state = PlayerState.WRESTLING
                player.vx = 0
                player.vy = 0
            for player in eng.defense_players:
                player.state = PlayerState.WRESTLING
                player.vx = 0
                player.vy = 0

            # Track this wrestling engagement
            eng_id = id(eng)
            self.active_wrestling[eng_id] = eng

    def _apply_engagement_physics(self, dt: float) -> None:
        """Stop engaged players from moving through each other."""
        for eng in self.engagements:
            all_off = list(eng.offense_players)
            all_def = list(eng.defense_players)

            # Each pair of opposing players pushes against each other
            for off_player in all_off:
                for def_player in all_def:
                    dx = def_player.x - off_player.x
                    dy = def_player.y - off_player.y
                    dist = max(1, (dx**2 + dy**2)**0.5)

                    if dist < self.ENGAGEMENT_DISTANCE:
                        # Slow both players down significantly
                        off_player.vx *= 0.7
                        off_player.vy *= 0.7
                        def_player.vx *= 0.7
                        def_player.vy *= 0.7

                        # Push apart to prevent overlap
                        if dist < 25:
                            push = 100 * dt
                            # Push in opposite directions
                            off_player.vx -= (dx / dist) * push
                            off_player.vy -= (dy / dist) * push
                            def_player.vx += (dx / dist) * push
                            def_player.vy += (dy / dist) * push

    def _evaluate_battles(self) -> None:
        """Evaluate each engagement battle - who wins and pushes through."""
        for eng in self.engagements:
            if not eng.offense_players or not eng.defense_players:
                continue

            # Calculate total strength for each side
            # Numbers advantage: each additional player adds 30 strength
            off_count = len(eng.offense_players)
            def_count = len(eng.defense_players)

            off_strength = sum(p.stats.strength for p in eng.offense_players)
            off_strength += (off_count - 1) * 30  # Numbers bonus

            def_strength = sum(p.stats.strength for p in eng.defense_players)
            def_strength += (def_count - 1) * 30  # Numbers bonus

            # Add randomness (±15%)
            off_roll = off_strength * (0.85 + random.random() * 0.30)
            def_roll = def_strength * (0.85 + random.random() * 0.30)

            # Determine winner and apply push
            if off_roll > def_roll:
                # Offense wins - push defense back
                win_margin = (off_roll - def_roll) / max(def_roll, 1)
                push_strength = min(80, 30 + win_margin * 50)
                self._push_team(eng.defense_players, eng.offense_players, push_strength)
            else:
                # Defense wins - push offense back
                win_margin = (def_roll - off_roll) / max(off_roll, 1)
                push_strength = min(80, 30 + win_margin * 50)
                self._push_team(eng.offense_players, eng.defense_players, push_strength)

    def _push_team(
        self,
        losers: Set[Player],
        winners: Set[Player],
        strength: float
    ) -> None:
        """Push losing team away from winners."""
        if not winners or not losers:
            return

        # Calculate winner center
        win_x = sum(p.x for p in winners) / len(winners)
        win_y = sum(p.y for p in winners) / len(winners)

        for loser in losers:
            dx = loser.x - win_x
            dy = loser.y - win_y
            dist = max(1, (dx**2 + dy**2)**0.5)

            # Push loser away from winners
            loser.vx += (dx / dist) * strength
            loser.vy += (dy / dist) * strength

    def is_engaged(self, player: Player) -> bool:
        """Check if a player is currently engaged in a battle."""
        return player in self.engaged_players

    def check_tackles(
        self,
        ball_carrier: Player,
        defenders: List[DefensivePlayer]
    ) -> Tuple[bool, Optional[DefensivePlayer]]:
        """Check if any defender tackles the ball carrier."""
        if ball_carrier.state == PlayerState.TACKLED:
            return False, None

        for defender in defenders:
            if defender.state in (PlayerState.TACKLED, PlayerState.WRESTLING):
                continue
            # Engaged defenders can't tackle
            if self.is_engaged(defender):
                continue

            dx = ball_carrier.x - defender.x
            dy = ball_carrier.y - defender.y
            dist = (dx**2 + dy**2) ** 0.5

            if dist <= self.tackle_distance:
                if defender.attempt_tackle(ball_carrier):
                    ball_carrier.get_tackled()
                    return True, defender

        return False, None

    def check_out_of_bounds(self, player: Player) -> bool:
        """Check if player is out of bounds (sidelines)."""
        margin = 5
        return (
            player.y <= FIELD_TOP + margin or
            player.y >= FIELD_BOTTOM - margin
        )

    def check_touchdown(self, ball_carrier: Player, direction: int) -> bool:
        """Check if ball carrier scored touchdown."""
        if direction > 0:  # Going right
            return ball_carrier.x >= RIGHT_ENDZONE_X
        else:  # Going left
            return ball_carrier.x <= LEFT_ENDZONE_X

    def check_safety(self, ball_carrier: Player, direction: int) -> bool:
        """Check if ball carrier is tackled in own end zone (safety)."""
        if direction > 0:  # Going right, own endzone is left
            return ball_carrier.x <= LEFT_ENDZONE_X
        else:  # Going left, own endzone is right
            return ball_carrier.x >= RIGHT_ENDZONE_X

    def check_catch_radius(
        self,
        ball_pos: Tuple[float, float],
        receiver: Player
    ) -> bool:
        """Check if receiver can catch the ball."""
        dx = ball_pos[0] - receiver.x
        dy = ball_pos[1] - receiver.y
        dist = (dx**2 + dy**2) ** 0.5
        return dist <= self.catch_radius

    def get_distance(self, player1: Player, player2: Player) -> float:
        """Get distance between two players."""
        dx = player2.x - player1.x
        dy = player2.y - player1.y
        return (dx**2 + dy**2) ** 0.5
