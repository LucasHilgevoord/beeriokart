import asyncio
from utils.constants import AudioSounds, KnownClients, ServerMessages
from states.state import State

class PreRaceState(State):
    def __init__(self, controller):
        super().__init__(controller)

    async def _setup(self):
        for player in self.controller.game.players:
            player.kart.is_force_stop = True
            self.controller.canbus.send_controls(player)

        self.controller.audio.play_sound(AudioSounds.race_start, blocking=True)
        
        print("[PRE-RACING] - Sending countdown start signal to frontend...")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend, { "event": ServerMessages.startCountdown }
        )
        
        self.request_start_signal()

        print("[PRE-RACING] - Resetting UI...")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend, { "event": ServerMessages.game }
        )

        print("[PRE-RACING] - Playing countdown sound...")
        self.controller.audio.play_sound(AudioSounds.countdown, blocking=True)


        self._setup_done = True
        self.controller.switch_state(self.controller.racing_state)

    def on_enter(self):
        print("[State] - Entering PreRace State")
        self._setup_done = False
        loop = asyncio.get_running_loop()
        self._setup_task = loop.create_task(self._setup())


    def on_exit(self):
        print("[State] - Exiting PreRace State")
        if self._setup_task and not self._setup_task.done():
            self._setup_task.cancel()

    async def update(self):
        while not self._setup_done:
            print(".", end="", flush=True)
            await asyncio.sleep(1)

    def request_start_signal(self):
        while True:
            try:
                user_input = input(f"Press 'p' to start the race...\n").strip().lower()
                if not user_input == 'p':
                    print("Please press 'p' to start the race.")
                    continue
                break
            except ValueError:
                print(f"Invalid Input. Please press 'p' to start the race.")