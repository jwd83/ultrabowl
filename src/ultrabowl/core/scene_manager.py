"""Scene manager for handling scene transitions."""

import pygame
from typing import Dict, Type, Optional

from ultrabowl.scenes.base_scene import Scene
from ultrabowl.core.game_state import GameState


class SceneManager:
    """Manages scene transitions and shared game state."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.scenes: Dict[str, Type[Scene]] = {}
        self.current_scene: Optional[Scene] = None
        self.game_state = GameState()

    def register(self, name: str, scene_class: Type[Scene]) -> None:
        """Register a scene class by name."""
        self.scenes[name] = scene_class

    def switch_to(self, name: str, data: Optional[dict] = None) -> None:
        """Switch to a registered scene."""
        if self.current_scene:
            exit_data = self.current_scene.exit()
            if exit_data:
                data = {**(data or {}), **exit_data}

        scene_class = self.scenes[name]
        self.current_scene = scene_class(self)
        self.current_scene.enter(data)

    def handle_event(self, event) -> None:
        """Pass event to current scene."""
        if self.current_scene:
            self.current_scene.handle_event(event)

    def update(self, dt: float) -> None:
        """Update current scene and check for transitions."""
        if self.current_scene:
            self.current_scene.update(dt)

            # Check for scene transition request
            if self.current_scene.done and self.current_scene.next_scene:
                self.switch_to(self.current_scene.next_scene)

    def draw(self) -> None:
        """Draw current scene."""
        if self.current_scene:
            self.current_scene.draw(self.screen)
