"""CPU defensive AI system."""

import random
from enum import Enum, auto
from typing import List, Optional

from ultrabowl.entities.player import Player, PlayerState, PlayerPosition
from ultrabowl.entities.defensive_player import DefensivePlayer


class DefensivePhase(Enum):
    """Current phase of defensive play."""
    PRE_SNAP = auto()
    PASS_RUSH = auto()
    COVERAGE = auto()
    PURSUIT = auto()


class DefensiveAI:
    """
    CPU defensive AI based on Tecmo Bowl patterns.

    Behaviors:
    1. Pass Rush: DL/LB pursue QB, try to sack
    2. Zone Coverage: DB cover zones
    3. Man Coverage: DB follow assigned receiver
    4. Pursuit: Everyone chases ball carrier
    """

    def __init__(self):
        self.phase = DefensivePhase.PRE_SNAP

        # AI tuning parameters
        self.pursuit_aggression = 0.6  # How directly AI pursues (0-1)
        self.dive_range = 40  # Distance to attempt dive tackle
        self.dive_chance = 0.15  # Chance to dive when in range

    def update(
        self,
        defenders: List[DefensivePlayer],
        offense: List[Player],
        ball_carrier: Optional[Player],
        qb: Optional[Player],
        ball_in_air: bool,
        dt: float
    ) -> None:
        """Update all defender AI."""

        # Determine current phase
        if ball_carrier and ball_carrier != qb and ball_carrier.has_ball:
            self.phase = DefensivePhase.PURSUIT
        elif ball_in_air:
            self.phase = DefensivePhase.COVERAGE
        elif qb and qb.has_ball:
            self.phase = DefensivePhase.PASS_RUSH
        else:
            self.phase = DefensivePhase.PRE_SNAP

        # Update each defender
        for defender in defenders:
            if defender.state == PlayerState.TACKLED:
                continue
            self._update_defender(defender, offense, qb, ball_carrier, ball_in_air, dt)

    def _update_defender(
        self,
        defender: DefensivePlayer,
        offense: List[Player],
        qb: Optional[Player],
        ball_carrier: Optional[Player],
        ball_in_air: bool,
        dt: float
    ) -> None:
        """Update individual defender AI."""

        if self.phase == DefensivePhase.PURSUIT:
            self._pursuit_behavior(defender, ball_carrier, dt)

        elif self.phase == DefensivePhase.PASS_RUSH:
            # DL and LB rush the passer
            if defender.position in (PlayerPosition.DL, PlayerPosition.LB):
                self._pass_rush_behavior(defender, qb, dt)
            else:
                self._coverage_behavior(defender, offense, ball_in_air, dt)

        elif self.phase == DefensivePhase.COVERAGE:
            self._coverage_behavior(defender, offense, ball_in_air, dt)

    def _pursuit_behavior(
        self,
        defender: DefensivePlayer,
        target: Optional[Player],
        dt: float
    ) -> None:
        """Chase the ball carrier."""
        if not target:
            return

        defender.pursuit_target = target
        defender.state = PlayerState.TACKLING

        dx = target.x - defender.x
        dy = target.y - defender.y
        dist = (dx**2 + dy**2) ** 0.5

        if dist < 1:
            return

        # Predict target position (lead the runner)
        lead_time = 0.25 * self.pursuit_aggression
        predict_x = target.x + target.vx * lead_time
        predict_y = target.y + target.vy * lead_time

        # Move toward predicted position
        dx = predict_x - defender.x
        dy = predict_y - defender.y
        dist = max(1, (dx**2 + dy**2) ** 0.5)

        defender.move(dx / dist * 0.6, dy / dist * 0.6)

        # Attempt dive tackle when close
        if dist < self.dive_range and defender.dive_cooldown <= 0:
            if random.random() < self.dive_chance:
                defender.dive()

    def _pass_rush_behavior(
        self,
        defender: DefensivePlayer,
        qb: Optional[Player],
        dt: float
    ) -> None:
        """Rush the quarterback."""
        if not qb:
            return

        defender.state = PlayerState.PASS_RUSHING

        dx = qb.x - defender.x
        dy = qb.y - defender.y
        dist = max(1, (dx**2 + dy**2) ** 0.5)

        # Add some randomness to rush angle to simulate moves
        angle_offset = (random.random() - 0.5) * 0.2

        defender.move((dx / dist + angle_offset) * 0.55, dy / dist * 0.55)

    def _coverage_behavior(
        self,
        defender: DefensivePlayer,
        offense: List[Player],
        ball_in_air: bool,
        dt: float
    ) -> None:
        """Cover receivers in zone or man."""
        defender.state = PlayerState.COVERAGE

        if defender.man_assignment and defender.man_assignment.state != PlayerState.TACKLED:
            # Man coverage - follow assigned player
            target = defender.man_assignment

            # Stay slightly behind the receiver (cushion)
            cushion = 20
            target_x = target.x - cushion if target.facing_right else target.x + cushion

            dx = target_x - defender.x
            dy = target.y - defender.y
            dist = max(1, (dx**2 + dy**2) ** 0.5)

            # Move faster if ball is in air
            speed_mult = 0.7 if ball_in_air else 0.5

            if dist > 15:
                defender.move(dx / dist * speed_mult, dy / dist * speed_mult)

        elif defender.zone:
            # Zone coverage - patrol zone area
            zone_x, zone_y = defender.zone

            dx = zone_x - defender.x
            dy = zone_y - defender.y
            dist = max(1, (dx**2 + dy**2) ** 0.5)

            # Only move if far from zone center
            if dist > 40:
                defender.move(dx / dist * 0.4, dy / dist * 0.4)
            else:
                # Small random movement within zone
                defender.move(
                    (random.random() - 0.5) * 0.2,
                    (random.random() - 0.5) * 0.2
                )
