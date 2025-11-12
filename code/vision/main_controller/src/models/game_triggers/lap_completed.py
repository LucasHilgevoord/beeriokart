from dataclasses import dataclass

@dataclass
class LapCompleted:
    name: str = "lapCompleted"
    player_id: int = 0
    lap: int = 0
    timestamp: int | None = None