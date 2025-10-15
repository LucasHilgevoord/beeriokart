from states.state import State

class EndState(State):
    def on_enter(self, controller):
        print("Entering End State")

    def on_exit(self, controller):
        print("Exiting End State")

    def handle(self, message, data):
        print("Handle not implemented in state")
        pass

    async def update(self, controller):
        pass