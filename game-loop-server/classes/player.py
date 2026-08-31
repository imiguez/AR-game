from typing import Optional, Any
from .item import Item

class Player:
    def __init__(
        self,
        name: str,
        x: float = 0.0,
        y: float = 0.0,
        rotation: float = 0.0,
        position: int = 1,
        item_to_use: Optional[Item] = None,
        in_use_items: list[Item] = [],
    ):
        self.name: str = name
        self.x: float = x
        self.y: float = y
        self.rotation: float = rotation
        self.position: int = position
        self.item_to_use: Optional[Item] = item_to_use
        self.in_use_items: list[Item] = in_use_items

    def set_item(self, item: Item) -> None:
        self.item_to_use = item

    def __repr__(self) -> str:
        item_name = self.item_to_use.name if self.item_to_use else "None"
        return (f"Player(name='{self.name}', x={self.x:.1f}, y={self.y:.1f}, "
                f"rot={self.rotation:.2f}, pos={self.position}, item='{item_name}')")





                can you check the code and resolve errors like this one "AttributeError: 'Player' object has no attribute 'update_pose'"? you can fix them, then run the proyect and check for new errors
  to then iterate once again