from .item import Item
from .player import Player
from typing import Any

class TurboBoost(Item):
    """
    Example power-up: gives the player a speed boost.
    """
    @property
    def name(self) -> str:
        return "Turbo Boost"

    def use(self, user: Player, game_state: Any) -> None:
        print(f"-> ACTIVATING: Speed boost for {user.name}!")
