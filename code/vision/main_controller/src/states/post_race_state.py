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
        while True:
            try:
                print("Press one of the following button\n")
                print("Press 'R' to Restart the race...\n")
                print("Press 'S' to Setup the race...\n")

                user_input = input("Please press your choice...\n").strip().lower()
               
                if user_input == "":
                    continue
               
                match user_input:
                    case "r":
                        self._setup_done = True

                        # Reset players
                        for player in self.controller.game.players:
                            player.reset()
                        
                        self.controller.switch_state(self.controller.pre_race_state)
                        return


                    case "s":
                        self._setup_done = True
                        self.controller.switch_state(self.controller.setup_state)
                        return

                        
                        
            except ValueError:
                print("Invalid Input. Please press existing choice to continue.")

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
