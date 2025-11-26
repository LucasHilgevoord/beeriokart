import random
from typing import List
from models.game_objects.item import Item, ItemType
from models.game_objects.player import Player

class ItemManager:
    def __init__(self, available_items: List[Item]):
        self.available_items = available_items

        # Idk if this is the best way to track active items per player
        self.active_items: List[Item] = []
        self.total_items_used: int = 0


    def give_random_item(self, player: Player) -> Item:
        """Pick a random item from the list and give it to the player."""
        if not self.available_items:
            raise ValueError("No items available to give")

        # Pick a random item from the available items
        template: Item = random.choice(self.available_items)
        item = Item(
            id=template.id,
            name=template.name,
            duration_in_ms=template.duration_in_ms,
            stun_duration_in_ms=template.stun_duration_in_ms,
            collision_radius=template.collision_radius,
            color=template.color,
            ui_id=self.total_items_used
        )
        player.item_inventory.append(item)

        print(f"Player {player.id} received item: {item.name}")
        self.total_items_used += 1
        return item
    

    def use_item(self, player: Player, item: Item):
        # Remove item from player's inventory
        player.item_inventory.remove(item)
        item.alive_time_in_ms = 0
        item.caster_id = player.id

        # Add it to keep track of active items
        self.active_items.append(item)

        # Activate item effect based on item type
        match item.id:
            case ItemType.RED_MUSHROOM.value:
                self.use_red_mushroom(player=player)
            case ItemType.BANANA.value:
                self.use_banana(player=player, banana=item)
            case _:
                print(f"Player {player.id} used an unknown item!")


    def on_item_hit(self, player: Player, item: Item):
        print(f"Player {player.id} hit by item: {item.name}")

        match item.id:
            case ItemType.BANANA.value:
                self.on_banana_hit(hit_player=player, banana=item)
            case _:
                print(f"Player {player.id} hit by an unknown item!")
        

    def remove_item(self, player: Player, item: Item):

        if item in self.active_items:
            self.active_items.remove(item)

        # Remove item effect based on item type
        match item.id:
            case ItemType.RED_MUSHROOM.value:
                self.remove_red_mushroom_boost(player=player)
            case _:
                print(f"Player {player.id} item {item.name} has been removed")


    def update(self, delta_time: float, players: List[Player]):
        # Update the time alive for each active item
        delta_ms = delta_time * 1000

        for item in self.active_items:
            item.alive_time_in_ms += delta_ms

            if item.duration_in_ms is not None and item.alive_time_in_ms >= item.duration_in_ms:
                # Find the caster based on item.caster_id
                caster = next((p for p in players if p.id == item.caster_id), None)

                if caster:
                    self.remove_item(caster, item)
                else:
                    if item in self.active_items:
                        self.active_items.remove(item)

    # Start Mushroom Logic--------------------------------------------------
    def use_red_mushroom(self, player: Player):
        print(f"Player {player.id} speed boosted by Red Mushroom!")
        player.kart.is_boosting = True


    def remove_red_mushroom_boost(self, player: Player):
        print(f"Player {player.id} Red Mushroom boost ended.")
        player.kart.is_boosting = False
    # End Mushroom Logic--------------------------------------------------

    # Start Banana Logic--------------------------------------------------
    def use_banana(self, player: Player, banana: Item):
        print(f"Player {player.id} dropped a Banana!")

        # Place the banana at the player's current position
        banana.position = player.kart.position

    def on_banana_hit(self, hit_player: Player, banana: Item):
        print(f"Player {hit_player.id} slipped on a Banana!")
        hit_player.kart.is_force_stop = True
        hit_player.kart.stun_countdown_in_ms = banana.stun_duration_in_ms

        self.remove_item(hit_player, banana)

    # End Banana Logic----------------------------------------------------