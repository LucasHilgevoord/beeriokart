from dataclasses import asdict
from utils.constants import KnownClients, ServerMessages
from states.state import State
import asyncio

class PostRaceState(State):
    def __init__(self, controller):
        super().__init__(controller)

    def _prep_setup_state(self):
        pass
        

    def _prep_pre_racing_state(self):
        pass
        

    def _clear_players(self):
        pass

    async def _setup(self):
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend,
            {
                "event": ServerMessages.gameUpdate,
                "payload": self.create_update_payload(),
            },
        )
        
        user_input = self.request_next_step()

        match user_input:
            case "r":
                self._setup_done = True
                self.controller.switch_state(self.controller.pre_race_state)

            case "s":
                self._setup_done = True
                self.controller.switch_state(self.controller.setup_state)



    def request_next_step(self) -> str:
        user_input = ""
        while True:
            try:
                print("Press one of the following button\n")
                print("Press 'R' to Restart the race...\n")
                print("Press 'S' to Setup the race...\n")

                user_input = input("Please press your choice...\n").strip().lower() 
                if user_input == "": 
                    continue

                if user_input == "r" or user_input == "s":
                    break
                else:
                    print(f"Please enter a valid choice.")
            except ValueError:
                print(f"Invalid input. Please enter 'R' or 'S'.")

        print(f"Chosen: {user_input}")
        return user_input

    def on_enter(self):
        print("[State] - Entering End State")
        self._setup_done = False
        loop = asyncio.get_running_loop()
        self._setup_task = loop.create_task(self._setup())


    def on_exit(self):
        print("[State] - Exiting End State")
        if self._setup_task and not self._setup_task.done():
            self._setup_task.cancel()

    async def update(self):
        while not self._setup_done:
            print(".", end="", flush=True)
            await asyncio.sleep(1)

    def create_update_payload(self):
        player_dtos = []
        for player in self.controller.game.players:
            player.reset()
            player_dtos.append(player.to_dto())
        
        players_payload = [asdict(dto) for dto in player_dtos]
        updates = {"players": players_payload}

        updates["items"] = []

        itemboxes = self.controller.game.track.itemboxes
        itemboxes_payload = [asdict(itembox) for itembox in itemboxes]
        updates["itemboxes"] = itemboxes_payload

        return {
            "updates": updates,
        }
