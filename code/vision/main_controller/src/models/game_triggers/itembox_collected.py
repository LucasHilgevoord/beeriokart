from dataclasses import dataclass

@dataclass
class ItemboxCollected:
    name: str = "itemboxCollected"
    itembox_id: int = 0
    player_id: int = 0
    timestamp: int | None = None