from multiprocessing import Process, Manager
import sys
import os

# Ensure the script directory is in the Python path to import local modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from players_detection import players_detection
from game_loop import game_loop

# ---------------------------------------------------------
# SERVER STARTUP
# ---------------------------------------------------------
if __name__ == "__main__":
    print("Starting Server with Multiprocessing (GIL-free)...")
    
    with Manager() as manager:
        # Shared state between independent processes
        shared_state = manager.dict()
        shared_state["game_running"] = True
        shared_state["latest_car_positions"] = {}
        
        # Create a shared lock for process synchronization
        state_lock = manager.Lock()
        
        # Create independent processes for vision and game logic
        vision_process = Process(target=players_detection, args=(shared_state, state_lock))
        # game_process = Process(target=game_loop, args=(shared_state, state_lock))

        # Start the processes
        vision_process.start()
        # game_process.start()

        # Wait for them to finish (e.g. when pressing 'q' in the vision window)
        vision_process.join()
        # game_process.join()
        
    print("Server shut down successfully.")