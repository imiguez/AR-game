from abc import ABC, abstractmethod

class Item(ABC):
    """
    Abstract Base Class acting as an interface for power-up items.
    All custom power-ups should inherit from this class and implement
    the required properties and methods.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Returns the unique name of the power-up.
        """
        pass

    # @abstractmethod
    # def use(self, user: 'Player', game_state: Any) -> None:
    #     """
    #     Executes the behavior and effects of the power-up when used.
        
    #     Args:
    #         user (Player): The player instance using the item.
    #         game_state (Any): The game state containing other players/track data.
    #     """
    #     pass

