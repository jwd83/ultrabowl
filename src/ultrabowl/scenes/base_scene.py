"""Base scene class for all game scenes."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ultrabowl.core.scene_manager import SceneManager


class Scene(ABC):
    """Abstract base class for all game scenes."""

    def __init__(self, scene_manager: "SceneManager"):
        self.scene_manager = scene_manager
        self.next_scene: Optional[str] = None
        self.done: bool = False

    def enter(self, data: Optional[dict] = None) -> None:
        """Called when scene becomes active. Override for setup."""
        pass

    def exit(self) -> Optional[dict]:
        """Called when leaving scene. Return data to pass to next scene."""
        return None

    @abstractmethod
    def handle_event(self, event) -> None:
        """Process pygame events."""
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        """Update scene logic. dt is delta time in seconds."""
        pass

    @abstractmethod
    def draw(self, surface) -> None:
        """Render scene to surface."""
        pass

    def switch_to(self, scene_name: str) -> None:
        """Request transition to another scene."""
        self.next_scene = scene_name
        self.done = True
