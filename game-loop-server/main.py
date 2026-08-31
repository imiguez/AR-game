import sys
import os
import threading
import argparse
import time

# Ensure the script directory is in the Python path to import local modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from players_detection import players_detection
from game_loop import game_loop
from visual_debugger import run_visual_debugger
from classes.player import Player
from classes.shield import Shield

if __name__ == "__main__":
    # Setup argparse to configure execution mode
    parser = argparse.ArgumentParser(description="Start the Game Loop Server.")
    parser.add_argument(
        "--mode", 
        choices=["debug", "prod"], 
        default="debug", 
        help="Run server in 'debug' mode (opens visualization window) or 'prod' mode (headless console only)."
    )
    args = parser.parse_args()

    print(f"Starting Server in '{args.mode.upper()}' mode using Threading...")

    # Pre-configure the players (cars) in the main script to share them across threads
    players = {
        1: Player(name="Green Car", position=1),
        2: Player(name="Red Car", position=2),
        3: Player(name="Blue Car", position=3),
        4: Player(name="Orange Car", position=4)
    }

    # Example: Equip some players with initial items to demonstrate functionality
    players[3].set_item(Shield())

    # Shared state dictionary
    shared_state = {
        "game_running": True,
        "paused": False,
        "frame_delay": 200,             # Default delay in ms (5 FPS) for visual debugging
        "latest_frame": None,           # Shared raw frame from CV thread
        "latest_corners_ids": (None, None), # Shared detected marker corners
        "players": players              # Shared player instances dict
    }

    # Thread synchronization lock
    state_lock = threading.Lock()

    # Create threads for vision processing and game loop logic
    vision_thread = threading.Thread(
        target=players_detection, 
        args=(shared_state, state_lock), 
        name="VisionThread",
        daemon=True
    )
    game_thread = threading.Thread(
        target=game_loop, 
        args=(shared_state, state_lock), 
        name="GameLoopThread",
        daemon=True
    )

    # Start the daemon threads
    vision_thread.start()
    game_thread.start()

    if args.mode == "debug":
        # OpenCV GUI window must run on the main thread for OS compatibility
        try:
            run_visual_debugger(shared_state, state_lock)
        except KeyboardInterrupt:
            print("\nKeyboardInterrupt received. Shutting down...")
            with state_lock:
                shared_state["game_running"] = False
    else:
        # Prod mode (headless) - just wait for threads to finish or user to hit Ctrl+C
        print("[Server] Running in headless mode. Press Ctrl+C to terminate.")
        try:
            while True:
                with state_lock:
                    if not shared_state["game_running"]:
                        break
                time.sleep(0.5)
        except KeyboardInterrupt:
            print("\nKeyboardInterrupt received. Shutting down...")
            with state_lock:
                shared_state["game_running"] = False

    # Wait for all threads to terminate safely
    print("[Server] Waiting for threads to exit...")
    time.sleep(0.5)
    print("Server shut down successfully.")