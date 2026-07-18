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
        print(f"[Vision Process] Error: Could not open video source '{video_source}'.")
    else:
        print(f"[Vision Process] Successfully opened video source '{video_source}'.")
    
    # Basic ArUco configuration using a predefined 4x4 dictionary with 50 markers
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    aruco_params = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(aruco_dict, aruco_params)

    # Color mapping for car IDs to make debugging visually intuitive (BGR format)
    CAR_COLORS = {
        1: (0, 200, 0),     # Green
        2: (0, 0, 220),     # Red
        3: (240, 50, 50),   # Blue
        4: (0, 140, 240)    # Orange
    }

    # Configuration for interactive speed/playback control
    frame_delay = 200  # Default delay in ms (5 FPS) for slow-motion observation
    paused = False
    last_annotated_frame = None

    while shared_state.get("game_running", True) and cap.isOpened():
        if not paused:
            ret, frame = cap.read()
            if not ret:
                # If the video ends, restart it to keep testing
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            # Detect ArUco markers
            corners, ids, rejected = detector.detectMarkers(frame)

            new_positions = {}
            if ids is not None:
                # Draw standard ArUco boundaries
                # cv2.aruco.drawDetectedMarkers(frame, corners, ids)
                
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
                    
                    new_positions[car_id] = {
                        "x": center_x,
                        "y": center_y,
                        "angle": angle
                    }

                    # --- Custom Telemetry Annotation overlays ---
                    color = CAR_COLORS.get(car_id, (0, 255, 255))
                    
                    # 1. Draw center circle indicator
                    cv2.circle(frame, (center_x, center_y), 42, (0, 255, 255), 1)

                    # 2. Draw heading vector arrow (direction of travel)
                    side_len = math.sqrt(dx**2 + dy**2)
                    arrow_len = int(side_len * 1.5)
                    end_x = int(center_x + arrow_len * math.cos(angle))
                    end_y = int(center_y - arrow_len * math.sin(angle))
                    cv2.arrowedLine(frame, (center_x, center_y), (end_x, end_y), color, 2, tipLength=0.25)

                    # 3. Draw a text label tag above the car
                    angle_deg = math.degrees(angle)
                    lbl = f"ID:{car_id} ({center_x},{center_y}) {angle_deg:.0f} deg"
                    # Black text outline for readability
                    # cv2.putText(frame, lbl, (center_x - 45, center_y - 25), 
                    #             cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 3, cv2.LINE_AA)
                    # Main text
                    # cv2.putText(frame, lbl, (center_x - 45, center_y - 25), 
                    #             cv2.FONT_HERSHEY_SIMPLEX, 0.38, color, 1, cv2.LINE_AA)

            # Update the shared state
            with state_lock:
                shared_state["latest_car_positions"] = new_positions
                
            last_annotated_frame = frame.copy()
        else:
            # If paused, render the last annotated frame with a blinking "PAUSED" watermark
            frame = last_annotated_frame.copy()
            height, width = frame.shape[:2]
            if int(time.time() * 2) % 2 == 0:
                cv2.rectangle(frame, (width // 2 - 100, height // 2 - 35), (width // 2 + 100, height // 2 + 15), (0, 0, 0), -1)
                cv2.rectangle(frame, (width // 2 - 100, height // 2 - 35), (width // 2 + 100, height // 2 + 15), (0, 0, 255), 2)
                cv2.putText(frame, "PAUSED", (width // 2 - 60, height // 2 + 3), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2, cv2.LINE_AA)

        # --- Draw Telemetry HUD Panel Overlay (Top-Left Corner) ---
        hud_x, hud_y = 15, 15
        hud_w, hud_h = 360, 45 + 30 * max(1, len(new_positions)) + 15
        
        # Draw translucent background rectangle
        overlay = frame.copy()
        cv2.rectangle(overlay, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), (15, 15, 15), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
        
        # Border
        cv2.rectangle(frame, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), (0, 255, 255), 2)
        
        # Header
        cv2.putText(frame, "REAL-TIME CAR TELEMETRY", (hud_x + 15, hud_y + 25), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.line(frame, (hud_x + 10, hud_y + 35), (hud_x + hud_w - 10, hud_y + 35), (100, 100, 100), 1, cv2.LINE_AA)

        # Draw details for each active car
        if not new_positions:
            cv2.putText(frame, "NO PLAYERS DETECTED", (hud_x + 15, hud_y + 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
        else:
            row_y = hud_y + 60
            for car_id, pos in sorted(new_positions.items()):
                color = CAR_COLORS.get(car_id, (0, 255, 255))
                angle_deg = math.degrees(pos["angle"])
                txt = f"Car {car_id:02d} | Pos: ({pos['x']:3d}, {pos['y']:3d}) | Rot: {angle_deg:+.1f} deg"
                cv2.putText(frame, txt, (hud_x + 15, row_y), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1, cv2.LINE_AA)
                row_y += 30

        # --- Draw Status Control Bar (Bottom Overlay) ---
        height, width = frame.shape[:2]
        status_bar_h = 35
        status_overlay = frame.copy()
        cv2.rectangle(status_overlay, (0, height - status_bar_h), (width, height), (10, 10, 10), -1)
        cv2.addWeighted(status_overlay, 0.85, frame, 0.15, 0, frame)
        cv2.line(frame, (0, height - status_bar_h), (width, height - status_bar_h), (80, 80, 80), 1, cv2.LINE_AA)
        
        # Build status message
        fps_val = 1000.0 / frame_delay
        status_str = f"SPEED: {fps_val:.1f} FPS ({frame_delay}ms) | STATE: {'PAUSED' if paused else 'PLAYING'} | Controls: [Space] Pause/Play  [+] Slower  [-] Faster  [q] Quit"
        cv2.putText(frame, status_str, (15, height - 12), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (220, 220, 220), 1, cv2.LINE_AA)

        # Render complete frame
        cv2.imshow("Debug Vision", frame)
        
        # Responsive key checking
        wait_time = 50 if paused else frame_delay
        key = cv2.waitKey(wait_time) & 0xFF
        
        if key == ord(' '):
            paused = not paused
            print(f"[Vision Process] Playback {'paused' if paused else 'resumed'}.")
        elif key == ord('+') or key == ord('='):
            frame_delay = min(2000, frame_delay + 50)
            print(f"[Vision Process] Delay increased to {frame_delay}ms ({1000.0/frame_delay:.1f} FPS).")
        elif key == ord('-') or key == ord('_'):
            frame_delay = max(10, frame_delay - 50)
            print(f"[Vision Process] Delay decreased to {frame_delay}ms ({1000.0/frame_delay:.1f} FPS).")
        elif key == ord('q') or key == 27:  # 'q' or ESC
            with state_lock:
                shared_state["game_running"] = False
            break

    cap.release()
    cv2.destroyAllWindows()
    print("[Vision Process] Vision loop finished.")
