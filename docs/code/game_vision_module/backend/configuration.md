# Configuration
We used JSON config files for most of the game data. These were easy to edit and made it possible to change settings without changing code.

At the start of the game, the game state is created. This game state keeps track of all important data such as the players, the selected track, lap count and current game progress. These are all selectable by the user, so you can change your race however you want. Some parameters are already set, such as when you choose a certain track, or player limit.

## Game Config
The game configuration defines global settings that apply to the entire game session. These settings are loaded at startup and act as defaults or constraints for the rest of the system.

Examples of values defined in the game configuration include:

- Maximum number of players
- Default lap count
- Projector resolution
- Audio settings
- Debug and simulation modes
- Color ranges used for kart detection

### Game Config Class

```py
@dataclass
class GameState:
    projector_resolution: ProjectorResolution | None = None
    track: Track | None = None
    lap_count: int | None = None
    players: List[Player] | None = None
    

@dataclass
class GameConfig:
    max_players: int
    selected_map: int
    lap_count: int
    projector_resolution: ProjectorResolution
    max_items_in_inventory: int
    play_sounds: bool
    use_default_setup: bool
    countdown_duration: int
    debug_mode: bool
    use_simulator: bool
    default_player_count: int
    default_simulation_player_count: int
    color_ranges: List[ColorRange]
```

### Example Game Config (`game_config.json`)

```json
{
  "max_players": 4,
  "lap_count": 3,
  "selected_map": 1,
  "projector_resolution": {
    "width": 1920,
    "height": 1080
  },
  "max_items_in_inventory": 1,
  "play_sounds": true,
  "use_default_setup": false,
  "countdown_duration": 3,
  "debug_mode": true,
  "use_simulator": false,
  "default_player_count": 2,
  "default_simulation_player_count": 4,
  "color_ranges": [
    {
      "color": "orange",
      "player_id": 0,
      "lower": [5, 120, 100],
      "upper": [20, 255, 255]
    }
  ]
}
```

## Track Config
A track configuration includes:

* Track name and identifier
* SVG file for rendering and boundary detection
* Itembox positions
* Checkpoints and their widths
* Player start positions
* Player card UI positions
* Background audio

All positions are stored as **normalized values (0–1)** so tracks scale automatically with different projector resolutions.

### Track Class

```py
@dataclass
class Track:
    id: int
    name: str
    svg: str
    itemboxes: List[Itembox]
    background_audio: str
    checkpoints: List[Checkpoint]
    player_start_positions: List[Vector2D]
    player_card_positions: List[Vector2D]
```

### Example Track Config (`track_config.json`)

```json
{
  "id": 0,
  "name": "Beeriokart Stadium",
  "svg": "beeriokart-stadium.svg",
  "itemboxes": [
    { "id": 0, "position": { "x": 0.35, "y": 0.08 } },
    { "id": 1, "position": { "x": 0.35, "y": 0.15 } }
  ],
  "background_audio": "goldmine",
  "checkpoints": [
    {
      "id": 0,
      "position": { "x": 0.58, "y": 0.84 },
      "width": 299
    },
    {
      "id": 1,
      "position": { "x": 0.76, "y": 0.83 },
      "width": 299
    }
  ],
  "player_start_positions": [
    { "x": 0.49, "y": 0.78 },
    { "x": 0.45, "y": 0.88 }
  ],
  "player_card_positions": [
    { "x": 0.34, "y": 0.60 },
    { "x": 0.65, "y": 0.60 }
  ]
}
```

## Item Config
Item configuration includes:

* Item ID and type
* Item name
* Effect duration
* Collision radius
* Stun duration (if applicable)

### Item Class

```py
class ItemType(Enum):
    RED_MUSHROOM = 0
    BANANA = 1
    GREEN_SHELL = 2
    COIN = 5
    BOOMERANG = 6
    RED_SHELL = 7


@dataclass
class Item:
    id: int
    type_id: int
    name: str
    alive_time_in_ms: int = 0
    duration_in_ms: int | None = None
    stun_duration_in_ms: int | None = None
    position: Vector2D | None = None
    collision_radius: float | None = None
    caster_id: int | None = None
```

### Example Item Config (`item_config.json`)

```json
[
  {
    "id": 0,
    "type_id": 0,
    "name": "red-mushroom",
    "duration_in_ms": 2000
  },
  {
    "id": 1,
    "type_id": 1,
    "name": "banana",
    "collision_radius": 50.0,
    "stun_duration_in_ms": 1000
  }
]
```
