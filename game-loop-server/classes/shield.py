from typing import Any
from .item import Item
from .player import Player

class Shield(Item):
    """
    Example power-up: protects the user from hits or obstacles.
    """
    @property
    def name(self) -> str:
        return "Energy Shield"

    def use(self, user: Player, game_state: Any) -> None:
        print(f"-> ACTIVATING: Protection shield for {user.name}!")
        # Example modification logic:
        # user.is_invulnerable = True
