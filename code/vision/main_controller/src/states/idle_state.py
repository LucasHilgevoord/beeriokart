from states.state import State
from utils.constants import KnownClients

class IdleState(State):
    def on_enter(self, controller):
        print("Entering Idle State")
        print("Press 'p' then 'enter' to start playing...")

    def on_exit(self, controller):
        print("Exiting Idle State")

    def handle(self, message, data):
        print("Handle not implemented in state")
        pass

    async def update(self, controller):
        # TODO: Handle user input from frontend or physical button?
        user_input = input(">> ").strip().lower()
        if user_input == "p":
            await controller.server.send_message_to_client(
                KnownClients.Frontend, { "event": "game:start" }
            )

            controller.switch_state(controller.playing_state)
        # controller.switch_state(controller.playing_state)