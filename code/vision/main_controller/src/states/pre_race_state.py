from states.state import State

class PreRaceState(State):
    def __init__(self, controller):
        super().__init__(controller)

    def on_enter(self):
        print("[State] - Entering PreRace State")

        # TODO: Insert force stop on all karts

        # TODO: Start pre race audio

        # TODO: Wait until user start signal

        # TODO: Send Countdown through socket to Frontend
        # If countdown is 0

        self.controller.switch_state(self.controller.racing_state)

    def on_exit(self):
        print("[State] - Exiting PreRace State")

    async def update(self):
        pass