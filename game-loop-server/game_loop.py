import time

def game_loop(shared_state, state_lock):
    print("Game Loop thread/process started.")
    
    fps = 30
    interval = 1.0 / fps
    
    while shared_state.get("game_running", True):
        start_time = time.time()
        
        # Read shared variables using the lock
        with state_lock:
            cars = shared_state.get("latest_car_positions", {})
        
        # --- GAME LOGIC ---
        # Process your game logic based on computer vision here.
        if cars:
            print(f"[Game Loop] Current state: {len(cars)} cars detected (IDs: {list(cars.keys())}).")
            
        # Control FPS (constant refresh rate)
        end_time = time.time()
        elapsed_time = end_time - start_time
        wait_time = max(0.001, interval - elapsed_time)
        time.sleep(wait_time)
        
    print("Game Loop thread/process finished.")
