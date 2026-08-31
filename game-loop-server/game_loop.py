import time
import math

def game_loop(shared_state, state_lock):
    print("[Game Loop] Loop thread started.")
    
    fps = 10  # Reduced print frequency so it doesn't flood the console
    interval = 1.0 / fps
    
    while True:
        start_time = time.time()
        
        # Check if game is running and retrieve player snapshot
        with state_lock:
            if not shared_state.get("game_running", True):
                break
            # Create a shallow copy list of active player objects
            players = list(shared_state.get("players", {}).values())
        
        # --- GAME LOGIC ---
        # Process game state based on player positions and orientations
        if players:
            player_details = [
                f"{p.name} -> Pos: ({p.x:3d}, {p.y:3d}), Heading: {math.degrees(p.rotation):+6.1f} deg, Item: {p.item.name if p.item else 'None'}"
                for p in players
            ]
            print(f"[Game Loop] Active Players: [ {', '.join(player_details)} ]")
            
        # Control FPS (constant refresh rate)
        end_time = time.time()
        elapsed_time = end_time - start_time
        wait_time = max(0.001, interval - elapsed_time)
        time.sleep(wait_time)
        
    print("[Game Loop] Loop thread finished.")
