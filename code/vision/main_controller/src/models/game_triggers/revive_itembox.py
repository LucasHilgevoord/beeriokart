from dataclasses import dataclass
from typing import Optional

@dataclass
class ReviveItembox:
    name: str = "reviveItembox"
    itembox_id: int = 0
    timestamp: int | None = None
