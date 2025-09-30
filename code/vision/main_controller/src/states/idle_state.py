from states.state import State

class IdleState(State):
    def on_enter(self, controller):
        print("Entering Idle State")
        print("Press 'p' then 'enter' to start playing...")

    def on_exit(self, controller):
        print("Exiting Idle State")

    def handle(self, message, data):
        print("Handle not implemented in state")
        pass

    def update(self, controller):
        # TODO: Handle user input from frontend or physical button?
        user_input = input(">> ").strip().lower()
        if user_input == "p":
            controller.switch_state(controller.playing_state)