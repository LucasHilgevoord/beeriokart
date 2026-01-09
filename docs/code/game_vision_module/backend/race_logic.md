# Race Logic

The race logic is responsible for handling all game related behavior during a race, including progress tracking, lap counting, placement calculation, and item interactions. This logic is split across several components.

- Track Observer
- Track Processor
- Item Manager
- Track Simulator

![Simulator](../../../assets/frontend/checkpoints.png)

## **Track Observer**

The Track Observer monitors everything that happens on the track. It checks kart movement and detects events without modifying game state. The observer forwards all detected events to the Track Processor.

### Calculating player race placement
Placement is calculated by sorting players based on lap count, checkpoint index, and distance to the next checkpoint line:

```py
sorted_players = sorted(
    self.players,
    key=lambda p: (
        -p.current_lap,
        -p.current_checkpoint_index,
        self._get_distance_to_closest_point_on_next_checkpoint(p)
    )
)
```

### Checkpoint crossings
During the race, the system checks whether the movement of a kart crosses this line by comparing 
its previous and current position. If the movement segment intersects the checkpoint line, the checkpoint is passed. This approach made checkpoint detection more reliable. Checkpoint crossings are detected by comparing the previous and current kart position and checking if this movement intersects a checkpoint line:

```py
if do_segments_intersect(old_pos, new_pos, checkpoint.line_start, checkpoint.line_end):
    await self.track_processor.on_checkpoint_crossed(player, next_checkpoint_id)
```

### Detecting Collisions
Itembox collisions are detected by checking the distance between a kart and each active itembox on the track. A simple radius collision check is used to determine if a kart gets the itembox.

```py
if collides(player.kart.position, box.position, pickup_radius):
    self.track_processor.on_itembox_collected(player, box)
```

Collisions with active items (such as bananas) are detected in a similar way. Each active item has a position and collision radius defined in its configuration.

```py
if collides(player.kart.position, item.position, collision_radius):
    self.track_processor.on_item_collision(player, item)
```
To prevent immediate collisions, a short delay is applied before the item can affect the player who placed it. Once a collision is detected, further handling is done in the Item Manager.

<!-- ----------------------------------- -->

## **Track Processor**
The Track Processor applies the actual race rules. It updates the game state based on events received from the Track Observer.

### Checkpoints
Checkpoints are built during setup as line segments instead of single points. These checkpoints are used to determine the placement of a kart in the race. The single points are defined in the track configuration, but using a single point would be inaccurate as a player could pass the checkpoint slightly to the side without being detected. Instead, each checkpoint is set up as a full line that spans the with of the track at that point.

Each line spans the width of the track at that checkpoint position.
```py
half_width = checkpoint.width / 2
checkpoint.line_start = Vector2D(
    checkpoint.position.x + perp_x * half_width,
    checkpoint.position.y + perp_y * half_width
)
checkpoint.line_end = Vector2D(
    checkpoint.position.x - perp_x * half_width,
    checkpoint.position.y - perp_y * half_width
)
```

### Update Lap Counts
When a checkpoint is crossed, the player’s checkpoint index is updated. Crossing checkpoint `0` triggers lap handling:
```py
player.current_checkpoint_index = checkpoint_id
if checkpoint_id == 0:
    await self._on_player_crossed_finish_line(player)
```

Laps must be completed in order; missing a checkpoint blocks further progress.

### Finish Logic
If the lap count limit is reached, the player is marked as finished and the frontend is notified. Once all players are finished, the race ends.

```py
if (player.current_lap) >= self.lap_count:
    player.is_finished = True
```

### Itembox Behavior
When a kart collides with an active itembox, the itembox is disabled, an item may be granted, and a respawn is scheduled:

```py
itembox.is_active = False
self.item_manager.give_random_item(player)
self._scheduled_itembox_respawns[itembox.id] = time.time() + 5.0
```

### Effects
The Track Processor also applies and updates effects such as stun or forced stop states:
```py
if player.kart.stun_countdown_in_ms <= 0:
    player.kart.is_force_stop = False
```

<!-- ----------------------------------- -->

## **Item Manager**
The Item Manager controls all item related behavior, including inventory handling, activation, and cleanup.

### Receiving an Item
Items are copied from configuration templates and added to the player inventory. For now we only use a randomizer to determine the item of a player. This could eventually be upgraded to a weighted item list, so that some items appear more often then others or based on the players placement in the race.

```py
template = random.choice(self.available_items)
item = deepcopy(template)
player.item_inventory.append(item)
```

### Using an Item
When an item is used, it is removed from inventory and activated based on its type:

```py
match item.type_id:
    case ItemType.RED_MUSHROOM.value:
        self.use_red_mushroom(player)
    case ItemType.BANANA.value:
        self.use_banana(player, item)
```

### Removing an Item
Time-based items are removed once their duration expires:

```py
if item.alive_time_in_ms >= item.duration_in_ms:
    self.remove_item(caster, item)
```

### On Item Hit

When a kart collides with an active item, a signal is given to the processor:

```py
if collides(player.kart.position, item.position, collision_radius):
    self.track_processor.on_item_collision(player, item)
```

### Items and Their Effects
For this prototype, two items are implemented:

* **Red Mushroom**: temporary speed boost
* **Banana**: stuns the kart on collision

<!-- ----------------------------------- -->

## **Track Simulator**
The Track Simulator replaces camera based input during testing. It generates kart positions and follows the same logic flow as the real system. Instead of vision data, karts move toward randomly selected points on the next checkpoint line:

```py
t = random.random()
px = posA.x + (posB.x - posA.x) * t
py = posA.y + (posB.y - posA.y) * t
```

Items are used at random intervals so we could also test how the items behaved:

```py
if random.randint(1, self.use_chance_for_item_use) == 1:
    self.item_manager.use_item(player, player.item_inventory[0])
```