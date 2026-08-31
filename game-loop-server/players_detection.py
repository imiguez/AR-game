import cv2
import math
import os
import time

def players_detection(shared_state, state_lock):
    # Load the test video (mock)
    video_source = "video_prueba_aruco.mp4"
    if not os.path.exists(video_source):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        video_source = os.path.join(script_dir, "video_prueba_aruco.mp4")
        
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        print(f"[Vision Thread] Error: Could not open video source '{video_source}'.")
        with state_lock:
            shared_state["game_running"] = False
        return
    else:
        print(f"[Vision Thread] Successfully opened video source '{video_source}'.")
    
    # Basic ArUco configuration using a predefined 4x4 dictionary with 50 markers
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    aruco_params = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(aruco_dict, aruco_params)

    from classes.player import Player  # Import here to avoid circular imports

    while True:
        # Check if we should stop or if playback is paused
        with state_lock:
            if not shared_state.get("game_running", True):
                break
            paused = shared_state.get("paused", False)
            frame_delay = shared_state.get("frame_delay", 200)

        if paused:
            time.sleep(0.05)
            continue

        ret, frame = cap.read()
        if not ret:
            # If the video ends, restart it to keep testing
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        # Detect ArUco markers
        corners, ids, rejected = detector.detectMarkers(frame)

        new_positions = {}
        if ids is not None:
            for i, car_id_np in enumerate(ids.flatten()):
                car_id = int(car_id_np)
                corners_array = corners[i][0]  # shape (4, 2)
                
                # Calculate center coordinates (average of the 4 corner points)
                center_x = int(corners_array[:, 0].mean())
                center_y = int(corners_array[:, 1].mean())
                
                # Calculate orientation angle (in radians)
                dx = float(corners_array[1][0] - corners_array[0][0])
                dy = float(corners_array[1][1] - corners_array[0][1])
                angle = float(math.atan2(-dy, dx))
                
                new_positions[car_id] = (center_x, center_y, angle)

        # CRITICAL SECTION: Update shared state and player instances
        with state_lock:
            players = shared_state.get("players", {})
            for car_id, (x, y, angle) in new_positions.items():
                if car_id in players:
                    players[car_id].update_pose(x, y, angle)
                else:
                    # Dynamically instantiate a Player if not pre-configured
                    players[car_id] = Player(name=f"Car {car_id}", x=x, y=y, rotation=angle)
            
            # Save the latest raw frame and corners metadata for the visual debugger
            shared_state["latest_frame"] = frame.copy()
            shared_state["latest_corners_ids"] = (corners, ids) if ids is not None else (None, None)

        # Sleep to regulate frame rate based on the controlled delay
        time.sleep(frame_delay / 1000.0)

    cap.release()
    print("[Vision Thread] Vision loop finished.")
