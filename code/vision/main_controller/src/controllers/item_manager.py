from copy import deepcopy
import random
from typing import List
from communication.canbus import CanBus
from models.game_objects.item import Item, ItemType
from models.game_objects.player import Player
from controllers.audio_controller import AudioController
from utils.constants import AudioSounds

class ItemManager:
    def __init__(self, canbus: CanBus):
        self.canbus = canbus
        self.audio = AudioController()

    def setup(self, available_items: List[Item], players: List[Player]):
        self.available_items = available_items
        self.players = players

        # Idk if this is the best way to track active items per player
        self.active_items: List[Item] = []
        self.item_index = 0
        self._last_active_items_state = []


    def give_random_item(self, player: Player):
        """Pick a random item from the list and give it to the player."""
        if not self.available_items:
            raise ValueError("No items available to give")
        
        if player.is_finished:
            print("Player has finished, cannot give item.")
            return

        # Pick a random item from the available items
        self.item_index += 1
        template: Item = random.choice(self.available_items)
        item = deepcopy(template)
        item.id = self.item_index 
        player.item_inventory.append(item)

        print(f"Player {player.id} received item: {item.name}")
    

    def use_item(self, player: Player, item: Item | None):
        if player.is_finished:
            print("Player has finished, cannot use item.")
            return

        if item is None:
            if len(player.item_inventory) > 0:
                item = player.item_inventory[0]
            else:
                print(f"player {player.id} has no item")
                return
            
        ## TODO: Players are not allowed to throw items when they have finished.

        # Remove item from player's inventory
        player.item_inventory.remove(item)
        item.alive_time_in_ms = 0
        item.caster_id = player.id

        # Add it to keep track of active items
        self.active_items.append(item)

        # Activate item effect based on item type
        match item.type_id:
            case ItemType.RED_MUSHROOM.value:
                self.use_red_mushroom(player=player)
            case ItemType.BANANA.value:
                self.use_banana(player=player, banana=item)
            case _:
                print(f"Player {player.id} used an unknown item!")


    def on_item_hit(self, player: Player, item: Item):
        print(f"Player {player.id} hit by item: {item.name}")

        match item.type_id:
            case ItemType.BANANA.value:
                self.on_banana_hit(hit_player=player, banana=item)
                self.audio.play_sound(AudioSounds.banana_throw)
            case _:
                print(f"Player {player.id} hit by an unknown item!")
        

    def remove_item(self, player: Player, item: Item):
        # Force next update to detect the change
        if item in self.active_items:
            self.active_items.remove(item)

        # Remove item effect based on item type
        match item.type_id:
            case ItemType.RED_MUSHROOM.value:
                self.remove_red_mushroom_boost(player=player)
            case _:
                print(f"Player {player.id} item {item.name} has been removed")


    def update(self, delta_time: float) -> List[Item]:
        # Update the time alive for each active item
        delta_ms = delta_time * 1000

        for item in self.active_items:
            item.alive_time_in_ms += delta_ms

            if item.duration_in_ms is not None and item.alive_time_in_ms >= item.duration_in_ms:
                # Find the caster based on item.caster_id
                caster = next((p for p in self.players if p.id == item.caster_id), None)

                if caster:
                    self.remove_item(caster, item)
                else:
                    if item in self.active_items:
                        self.active_items.remove(item)
        return self.active_items

    # Start Mushroom Logic--------------------------------------------------
    def use_red_mushroom(self, player: Player):
        print(f"Player {player.id} speed boosted by Red Mushroom!")
        player.kart.is_boosting = True
        self.canbus.send_controls(player)
        self.audio.play_sound(AudioSounds.boost)
        


    def remove_red_mushroom_boost(self, player: Player):
        print(f"Player {player.id} Red Mushroom boost ended.")
        player.kart.is_boosting = False
        self.canbus.send_controls(player)

    # End Mushroom Logic--------------------------------------------------

    # Start Banana Logic--------------------------------------------------
    def use_banana(self, player: Player, banana: Item):
        print(f"Player {player.id} dropped a Banana!")

        # Place the banana at the player's current position
        banana.position = player.kart.position
        self.audio.play_sound(AudioSounds.banana_throw)

    def on_banana_hit(self, hit_player: Player, banana: Item):
        print(f"Player {hit_player.id} slipped on a Banana!")
        hit_player.kart.is_force_stop = True
        hit_player.kart.is_boosting = False
        self.canbus.send_controls(hit_player)
        
        hit_player.kart.stun_countdown_in_ms = banana.stun_duration_in_ms
        self.remove_item(hit_player, banana)
    # End Banana Logic----------------------------------------------------
    
    def get_updated_items(self) -> List[Item] | None:
        """Returns a list of items if a position or amount of items has changed"""
        changed = False

        if len(self.active_items) != len(self._last_active_items_state): 
            changed = True
        else:
            for item, prev_item in zip(self.active_items, self._last_active_items_state): 
                if item.id != prev_item.id or item.position != prev_item.position: 
                    changed = True 
                    break

        if changed: 
            self._last_active_items_state = deepcopy(self.active_items) 
            return self.active_items
        
        # No changes detected
        return None