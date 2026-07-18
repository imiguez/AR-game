import cv2
import math
import os

def players_detection(shared_state, state_lock):
    # Load the test video (mock)
    video_source = "video_prueba_aruco.mp4"
    if not os.path.exists(video_source):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        video_source = os.path.join(script_dir, "video_prueba_aruco.mp4")
        
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        print(f"[Vision Process] Error: Could not open video source '{video_source}'.")
    else:
        print(f"[Vision Process] Successfully opened video source '{video_source}'.")
    
    # Basic ArUco configuration using a predefined 4x4 dictionary with 50 markers
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    aruco_params = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(aruco_dict, aruco_params)

    while shared_state.get("game_running", True) and cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            # If the video ends, restart it to keep testing
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        # Detect ArUco markers
        corners, ids, rejected = detector.detectMarkers(frame)

        new_positions = {}
        if ids is not None:
            # Draw detected markers on the frame for visual debugging
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)
            
            for i, car_id_np in enumerate(ids.flatten()):
                car_id = int(car_id_np)
                
                # corners[i] has shape (1, 4, 2)
                corners_array = corners[i][0]  # shape (4, 2)
                
                # Calculate center X and Y (average of the 4 corner coordinates)
                center_x = int(corners_array[:, 0].mean())
                center_y = int(corners_array[:, 1].mean())
                
                # Calculate orientation angle (in radians)
                # The top-left corner is corners_array[0] and the top-right corner is corners_array[1].
                # The vector pointing from top-left to top-right defines the local X-axis (right direction) of the marker.
                dx = float(corners_array[1][0] - corners_array[0][0])
                dy = float(corners_array[1][1] - corners_array[0][1])
                
                # Since Y increases downwards in image coordinates, we negate dy to get standard Cartesian coordinates.
                angle = float(math.atan2(-dy, dx))
                
                new_positions[car_id] = {
                    "x": center_x,
                    "y": center_y,
                    "angle": angle
                }

        # CRITICAL SECTION: Update the shared state using the lock
        with state_lock:
            shared_state["latest_car_positions"] = new_positions

        # Show the video (optional, only for visual debugging)
        cv2.imshow("Debug Vision", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            with state_lock:
                shared_state["game_running"] = False
            break

    cap.release()
    cv2.destroyAllWindows()
    print("[Vision Process] Vision loop finished.")
