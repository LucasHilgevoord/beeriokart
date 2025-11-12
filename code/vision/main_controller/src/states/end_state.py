from states.state import State

class EndState(State):
    def __init__(self, controller):
        super().__init__(controller)

    def on_enter(self):
        print("[State] - Entering End State")

    def on_exit(self):
        print("[State] - Exiting End State")

    async def update(self):
        pass