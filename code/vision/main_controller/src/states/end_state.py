from states.state import State

class EndState(State):
    def on_enter(self, controller):
        print("Entering End State")

    def on_exit(self, controller):
        print("Exiting End State")

    async def update(self, controller):
        pass