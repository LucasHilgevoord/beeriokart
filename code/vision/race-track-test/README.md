# Track Simulator

## Getting Started
1. Creating a Virtual environment: `python -m venv venv`
2. Activate the venv: `venv\Scripts\Activate.ps1`
3. Install the dependencies in the venv: `pip install -r requirements.txt`

## Notes:
- The production app uses cairo for svg to png conversion, to make this work on windows wasn't as straight forward, so we use `svglib` and `reportlab` for this in the simulation.

## System Architecture
### Observer
The **Track Observer** is responsible for all race-progress tracking logic in the race. The responsibilities include:
- Building the checkpoint segments
- Detect whether a player drives through a line crossing of a checkpoint
- Update lap counts and checkpoint progression per player
- Calculating player placement (1st, 2nd, etc.)

#### Checkpoint System
We are using a checkpoint/gate/node system to calculate where the player is within a lap. This is done by 2D instead of 1D, where 1D is a single point which a player has to cross, and 2D is a line that the player has to cross. This makes it easier for a player to cross a checkpoint by having a larger area to cross over instead of a single point.

The checkpoint has the following properties:
- A central point (position)
- A Width of how long the line is
- A Line Start position
- A Line End position

The line start and end gets computed in the observer which creates the checkpoints. The points get placed to face the next checkpoint so it matches the curves of the track. To be specific:
1. Compute direction from previous to the next checkpoint
2. Normalize direction
3. Rotate 90° to get a perpendicular vector
4. Multiply by half the width
5. Create line_start and line_end

#### Placement System
Players are ranked by (higher = better):
1. Current lap
2. Current checkpoint
3. Distance to the closest point on the next checkpoint line

### Simulator
The **Track Simulator** is responsible for moving karts around the track. It does **not** handle race logic such as laps, checkpoints or placement. It focusses on the following:
- Updating kart positions
- Steering them towards target points *(a random point on the next checkpoint line)*
- Adding a cap to the maximum a kart can steer when it picks a new target point
- *Optinally* allowing mouse controlled movement for player 0 for testing.

### Visualizer
The **Track Visualizer** is repsonsible for rendering the simulation scene using `Tkinter`. It does the following:
- Loads in the track background using `reportlab` instead of `cairosvg`. Cairosvg is being used in the main project, but issues formed when trying to implement it in the simulation application.
- Visualizes checkpoints (points and lines)
- Visualizes paths between checkpoints
- Visualizes player spawnpoints
- Visualizes player karts and UI labels (ID, Lap, Placement)

# Sources 
- https://medium.com/analytics-vidhya/how-to-build-your-first-desktop-application-in-python-7568c7d74311
- https://docs.python.org/3/library/tkinter.html