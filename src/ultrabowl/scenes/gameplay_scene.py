"""Main gameplay scene handling each play."""

import pygame
from enum import Enum, auto
from typing import List, Optional

from ultrabowl.scenes.base_scene import Scene
from ultrabowl.entities.player import Player, PlayerPosition, PlayerState, PlayerStats
from ultrabowl.entities.offensive_player import OffensivePlayer
from ultrabowl.entities.defensive_player import DefensivePlayer
from ultrabowl.entities.field import Field
from ultrabowl.entities.ball import Ball
from ultrabowl.systems.physics import PhysicsSystem
from ultrabowl.systems.ai.defensive_ai import DefensiveAI
from ultrabowl.core.input_handler import InputHandler
from ultrabowl.core.game_state import PlayResult
from ultrabowl.ui.hud import HUD
from ultrabowl.data.plays import OFFENSIVE_PLAYS
from ultrabowl.constants import TURBO_MULTIPLIER


class PlayPhase(Enum):
    """Current phase of the play."""
    PRE_SNAP = auto()
    PLAY_LIVE = auto()
    PASS_IN_AIR = auto()
    POST_PLAY = auto()


class GameplayScene(Scene):
    """Main gameplay scene handling a single play."""

    def __init__(self, scene_manager):
        super().__init__(scene_manager)

        # Systems
        self.physics = PhysicsSystem()
        self.defensive_ai = DefensiveAI()
        self.input = InputHandler()

        # Entities
        self.field = Field()
        self.ball = Ball()
        self.offense: List[OffensivePlayer] = []
        self.defense: List[DefensivePlayer] = []

        # State
        self.phase = PlayPhase.PRE_SNAP
        self.controlled_player: Optional[Player] = None
        self.ball_carrier: Optional[Player] = None
        self.qb: Optional[OffensivePlayer] = None
        self.selected_receiver_index = 0
        self.receivers: List[OffensivePlayer] = []

        # UI
        self.hud = HUD()

        # Timers and results
        self.post_play_timer = 0.0
        self.play_result_message = ""
        self.yards_gained = 0

    def enter(self, data=None) -> None:
        """Set up the play."""
        gs = self.scene_manager.game_state
        self._setup_play(gs.offensive_play, gs.defensive_play)
        self.phase = PlayPhase.PRE_SNAP
        self.controlled_player = self.qb
        self.ball.reset()

    def _setup_play(self, off_play: str, def_play: str) -> None:
        """Initialize player positions for the play."""
        gs = self.scene_manager.game_state

        # Calculate line of scrimmage screen position
        los_x = self.field.yard_to_screen_x(gs.ball_position)

        # Clear previous players
        self.offense.clear()
        self.defense.clear()
        self.receivers.clear()

        # Get team colors
        team_color = gs.home_team.primary_color if gs.home_team else (0, 0, 255)
        cpu_color = gs.away_team.primary_color if gs.away_team else (255, 0, 0)

        # Get play definition for routes
        play_def = OFFENSIVE_PLAYS.get(off_play)

        # Create offensive players
        self._create_offense(los_x, team_color, play_def)

        # Create defensive players
        self._create_defense(los_x, cpu_color)

    def _create_offense(self, los_x: float, team_color: tuple, play_def) -> None:
        """Create offensive players."""
        center_y = 360

        # QB
        self.qb = OffensivePlayer(
            los_x - 60, center_y,
            PlayerPosition.QB,
            team_color,
            PlayerStats(speed=60, agility=70, strength=50)
        )
        self.qb.has_ball = True
        self.offense.append(self.qb)
        self.ball_carrier = self.qb

        # RB
        rb = OffensivePlayer(
            los_x - 100, center_y,
            PlayerPosition.RB,
            team_color,
            PlayerStats(speed=80, agility=85, strength=65)
        )
        if play_def and "RB" in play_def.routes:
            rb.set_route(play_def.routes["RB"])
        self.offense.append(rb)
        self.receivers.append(rb)

        # WR1 (top)
        wr1 = OffensivePlayer(
            los_x - 10, center_y - 160,
            PlayerPosition.WR,
            team_color,
            PlayerStats(speed=90, catching=85, agility=80)
        )
        if play_def and "WR1" in play_def.routes:
            wr1.set_route(play_def.routes["WR1"])
        self.offense.append(wr1)
        self.receivers.append(wr1)

        # WR2 (bottom)
        wr2 = OffensivePlayer(
            los_x - 10, center_y + 160,
            PlayerPosition.WR,
            team_color,
            PlayerStats(speed=85, catching=80, agility=75)
        )
        if play_def and "WR2" in play_def.routes:
            wr2.set_route(play_def.routes["WR2"])
        self.offense.append(wr2)
        self.receivers.append(wr2)

        # Offensive Line (5 linemen)
        ol_positions = [-60, -30, 0, 30, 60]
        for y_offset in ol_positions:
            ol = OffensivePlayer(
                los_x - 20, center_y + y_offset,
                PlayerPosition.OL,
                team_color,
                PlayerStats(strength=85, speed=30, agility=30)
            )
            self.offense.append(ol)

    def _create_defense(self, los_x: float, cpu_color: tuple) -> None:
        """Create defensive players."""
        center_y = 360

        # Defensive Line (3 players)
        dl_positions = [-40, 0, 40]
        for y_offset in dl_positions:
            dl = DefensivePlayer(
                los_x + 25, center_y + y_offset,
                PlayerPosition.DL,
                cpu_color,
                PlayerStats(strength=80, tackling=70, speed=50)
            )
            self.defense.append(dl)

        # Linebackers (2 players)
        lb_positions = [-90, 90]
        for y_offset in lb_positions:
            lb = DefensivePlayer(
                los_x + 80, center_y + y_offset,
                PlayerPosition.LB,
                cpu_color,
                PlayerStats(speed=70, tackling=80, strength=70)
            )
            self.defense.append(lb)

        # Cornerbacks (2 - man coverage on WRs)
        cb1 = DefensivePlayer(
            los_x + 50, center_y - 160,
            PlayerPosition.CB,
            cpu_color,
            PlayerStats(speed=85, tackling=60, agility=80)
        )
        cb1.man_assignment = self.receivers[1] if len(self.receivers) > 1 else None  # WR1
        self.defense.append(cb1)

        cb2 = DefensivePlayer(
            los_x + 50, center_y + 160,
            PlayerPosition.CB,
            cpu_color,
            PlayerStats(speed=80, tackling=65, agility=75)
        )
        cb2.man_assignment = self.receivers[2] if len(self.receivers) > 2 else None  # WR2
        self.defense.append(cb2)

        # Safety (zone coverage)
        safety = DefensivePlayer(
            los_x + 200, center_y,
            PlayerPosition.S,
            cpu_color,
            PlayerStats(speed=80, tackling=75, agility=70)
        )
        safety.zone = (los_x + 180, center_y)
        self.defense.append(safety)

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.phase == PlayPhase.POST_PLAY:
                    self.switch_to("play_select")

            # Cycle through receivers with left/right during pre-snap or QB control
            if self.phase in (PlayPhase.PRE_SNAP, PlayPhase.PLAY_LIVE):
                if self.controlled_player == self.qb:
                    if event.key == pygame.K_LEFT:
                        self.selected_receiver_index = (self.selected_receiver_index - 1) % len(self.receivers)
                    elif event.key == pygame.K_RIGHT:
                        self.selected_receiver_index = (self.selected_receiver_index + 1) % len(self.receivers)

    def update(self, dt: float) -> None:
        self.input.update()

        if self.phase == PlayPhase.PRE_SNAP:
            self._update_pre_snap(dt)
        elif self.phase == PlayPhase.PLAY_LIVE:
            self._update_play_live(dt)
        elif self.phase == PlayPhase.PASS_IN_AIR:
            self._update_pass_in_air(dt)
        elif self.phase == PlayPhase.POST_PLAY:
            self._update_post_play(dt)

    def _update_pre_snap(self, dt: float) -> None:
        """Handle pre-snap phase."""
        # Snap on A button press
        if self.input.state.action_a_pressed:
            self.phase = PlayPhase.PLAY_LIVE
            self.controlled_player = self.qb

    def _update_play_live(self, dt: float) -> None:
        """Main gameplay logic when play is active."""
        gs = self.scene_manager.game_state

        # Process player input
        dx, dy = self.input.get_movement_vector()

        if self.controlled_player:
            # Apply turbo speed boost
            speed_mult = TURBO_MULTIPLIER if self.input.state.turbo else 1.0
            self.controlled_player.move(dx * speed_mult, dy * speed_mult)

            # QB with ball - check for throw
            if self.controlled_player == self.qb and self.qb.has_ball:
                if self.input.state.action_b_pressed:
                    self._throw_pass()

            # Ball carrier (not QB) - check for special moves
            elif self.controlled_player.has_ball:
                # Spin move: A + B together
                if self.input.state.action_a and self.input.state.action_b:
                    self.controlled_player.spin()
                # Juke: direction + B
                elif self.input.state.action_b_pressed:
                    if self.input.state.move_up:
                        self.controlled_player.juke(-1)  # Juke up
                    elif self.input.state.move_down:
                        self.controlled_player.juke(1)  # Juke down
                # Dive for extra yards: A
                elif self.input.state.action_a_pressed:
                    self.controlled_player.dive()

        # Update offensive players (route running for receivers, blocking for OL)
        for player in self.offense:
            if player != self.controlled_player and not player.has_ball:
                if player in self.receivers and player.route:
                    player.run_route(dt)
                elif player.position == PlayerPosition.OL:
                    # OL actively engages nearest pass rusher
                    self._run_ol_blocking(player, dt)

        # Update defensive AI
        self.defensive_ai.update(
            self.defense,
            self.offense,
            self.ball_carrier,
            self.qb,
            False,  # Ball not in air
            dt
        )

        # Physics update
        all_players = self.offense + self.defense
        self.physics.update(all_players, dt)

        # Process all player engagements (collisions, battles)
        self.physics.process_engagements(self.offense, self.defense, self.ball_carrier, dt)

        # Check for tackles
        if self.ball_carrier:
            tackled, tackler = self.physics.check_tackles(self.ball_carrier, self.defense)
            if tackled:
                self._end_play(PlayResult.TACKLE)
                return

            # Check for touchdown
            if self.physics.check_touchdown(self.ball_carrier, gs.direction):
                self._end_play(PlayResult.TOUCHDOWN)
                return

            # Check out of bounds
            if self.physics.check_out_of_bounds(self.ball_carrier):
                self._end_play(PlayResult.OUT_OF_BOUNDS)
                return

    def _throw_pass(self) -> None:
        """Throw to selected receiver."""
        if not self.receivers:
            return

        target = self.receivers[self.selected_receiver_index]

        # Lead the receiver based on their velocity
        lead_time = 0.3
        target_x = target.x + target.vx * lead_time
        target_y = target.y + target.vy * lead_time

        self.ball.throw_to(self.qb.x, self.qb.y, target_x, target_y)
        self.qb.has_ball = False
        self.ball_carrier = None
        self.phase = PlayPhase.PASS_IN_AIR
        self.controlled_player = target

    def _update_pass_in_air(self, dt: float) -> None:
        """Update while ball is in flight."""
        self.ball.update(dt)

        # Player can control the target receiver
        dx, dy = self.input.get_movement_vector()
        if self.controlled_player:
            speed_mult = TURBO_MULTIPLIER if self.input.state.turbo else 1.0
            self.controlled_player.move(dx * speed_mult, dy * speed_mult)

        # Update all players
        for player in self.offense:
            if player != self.controlled_player:
                if player in self.receivers and player.route:
                    player.run_route(dt)
            player.update(dt)

        # Defense pursues ball destination
        self.defensive_ai.update(
            self.defense,
            self.offense,
            self.controlled_player,  # Treat receiver as ball carrier for AI
            self.qb,
            True,  # Ball in air
            dt
        )

        for defender in self.defense:
            defender.update(dt)

        self.physics.update(self.offense + self.defense, dt)

        # Process engagements while ball is in air
        self.physics.process_engagements(self.offense, self.defense, None, dt)

        # Check if ball reached target
        if self.ball.arrived:
            receiver = self.controlled_player
            if receiver and self.physics.check_catch_radius(self.ball.position, receiver):
                # Catch!
                receiver.has_ball = True
                self.ball_carrier = receiver
                self.phase = PlayPhase.PLAY_LIVE
            else:
                # Incomplete
                self._end_play(PlayResult.INCOMPLETE)

    def _update_post_play(self, dt: float) -> None:
        """Handle post-play phase."""
        self.post_play_timer -= dt
        if self.post_play_timer <= 0:
            self.switch_to("play_select")

    def _end_play(self, result: PlayResult) -> None:
        """Handle end of play."""
        self.phase = PlayPhase.POST_PLAY
        self.post_play_timer = 2.5

        gs = self.scene_manager.game_state

        if result == PlayResult.TOUCHDOWN:
            gs.add_score(gs.possession, 6)
            self.play_result_message = "TOUCHDOWN!"
            gs.setup_after_score(gs.possession)

        elif result in (PlayResult.TACKLE, PlayResult.OUT_OF_BOUNDS):
            self.yards_gained = self._calculate_yards_gained()
            play_result = gs.advance_down(self.yards_gained)

            if self.yards_gained >= 0:
                self.play_result_message = f"GAIN OF {self.yards_gained} YARDS"
            else:
                self.play_result_message = f"LOSS OF {abs(self.yards_gained)} YARDS"

            # Check if turned over on downs
            if gs.down == 1 and self.yards_gained < gs.yards_to_go:
                if gs.ball_position < gs.first_down_marker:
                    pass  # Normal down advance
                else:
                    self.play_result_message = "FIRST DOWN!"

        elif result == PlayResult.INCOMPLETE:
            self.play_result_message = "INCOMPLETE PASS"
            gs.down += 1
            if gs.down > 4:
                gs.turnover()
                self.play_result_message = "TURNOVER ON DOWNS!"

    def _calculate_yards_gained(self) -> int:
        """Calculate yards gained on the play."""
        if not self.ball_carrier:
            return 0

        gs = self.scene_manager.game_state
        start_yard = gs.line_of_scrimmage
        end_yard = self.field.screen_x_to_yard(self.ball_carrier.x)

        return end_yard - start_yard

    def _run_ol_blocking(self, blocker: OffensivePlayer, dt: float) -> None:
        """Make OL actively engage and block the nearest defender."""
        blocker.state = PlayerState.BLOCKING

        # Find nearest pass rusher (DL or LB)
        nearest_rusher = None
        nearest_dist = float('inf')

        for defender in self.defense:
            if defender.position not in (PlayerPosition.DL, PlayerPosition.LB):
                continue
            if defender.state == PlayerState.TACKLED:
                continue

            dx = defender.x - blocker.x
            dy = defender.y - blocker.y
            dist = (dx**2 + dy**2) ** 0.5

            if dist < nearest_dist:
                nearest_dist = dist
                nearest_rusher = defender

        if not nearest_rusher:
            return

        # Move toward the rusher to engage them
        dx = nearest_rusher.x - blocker.x
        dy = nearest_rusher.y - blocker.y
        dist = max(1, (dx**2 + dy**2) ** 0.5)

        # Only move if rusher is within blocking range but not too close
        if dist > 30 and dist < 120:
            # Move toward rusher at moderate speed
            blocker.move(dx / dist * 0.7, dy / dist * 0.7)
        elif dist <= 30:
            # In contact - stay engaged, slight movement to mirror rusher
            blocker.move(dx / dist * 0.3, dy / dist * 0.3)

    def draw(self, surface: pygame.Surface) -> None:
        gs = self.scene_manager.game_state

        # Draw field
        self.field.draw(surface, gs)

        # Draw players
        self._draw_players(surface)

        # Draw ball if in air
        if self.phase == PlayPhase.PASS_IN_AIR:
            self.ball.draw(surface)

        # Draw receiver highlights (when QB has ball)
        if self.phase in (PlayPhase.PRE_SNAP, PlayPhase.PLAY_LIVE):
            if self.controlled_player == self.qb and self.qb.has_ball:
                self._draw_receiver_highlights(surface)

        # Draw controlled player indicator
        if self.controlled_player and self.phase != PlayPhase.POST_PLAY:
            pygame.draw.circle(
                surface, (255, 255, 0),
                (int(self.controlled_player.x), int(self.controlled_player.y)),
                28, 3
            )

        # Draw HUD
        phase_text = self._get_phase_text()
        self.hud.draw(surface, gs, phase_text)

        # Draw result message during post-play
        if self.phase == PlayPhase.POST_PLAY:
            self.hud.draw_message(surface, self.play_result_message)

    def _draw_players(self, surface: pygame.Surface) -> None:
        """Draw all players."""
        # Draw offense
        for player in self.offense:
            surface.blit(player.image, player.rect)

            # Draw ball indicator on ball carrier
            if player.has_ball:
                pygame.draw.circle(
                    surface, (139, 69, 19),  # Brown
                    (int(player.x), int(player.y) - 30),
                    6
                )
                pygame.draw.circle(
                    surface, (255, 255, 255),
                    (int(player.x), int(player.y) - 30),
                    6, 1
                )

        # Draw defense
        for player in self.defense:
            surface.blit(player.image, player.rect)

    def _draw_receiver_highlights(self, surface: pygame.Surface) -> None:
        """Draw highlights on receivers to show passing targets."""
        for i, receiver in enumerate(self.receivers):
            if i == self.selected_receiver_index:
                # Selected receiver - bright highlight
                pygame.draw.circle(
                    surface, (255, 100, 100),
                    (int(receiver.x), int(receiver.y)),
                    32, 4
                )
                # Draw button hint
                font = pygame.font.Font(None, 24)
                hint = font.render("B", True, (255, 100, 100))
                surface.blit(hint, (int(receiver.x) - 6, int(receiver.y) - 45))
            else:
                # Other receivers - subtle highlight
                pygame.draw.circle(
                    surface, (200, 200, 100),
                    (int(receiver.x), int(receiver.y)),
                    28, 2
                )

    def _get_phase_text(self) -> str:
        """Get display text for current phase."""
        if self.phase == PlayPhase.PRE_SNAP:
            return "PRESS SPACE TO SNAP"
        elif self.phase == PlayPhase.PLAY_LIVE:
            if self.controlled_player == self.qb:
                return "SHIFT TO PASS"
            else:
                return "RUN!"
        elif self.phase == PlayPhase.PASS_IN_AIR:
            return "CATCH IT!"
        return ""
