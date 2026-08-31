import cv2
import math
import time
from typing import Dict, Any

def run_visual_debugger(shared_state: Dict[str, Any], state_lock: Any):
    """
    GUI debugger thread that handles rendering the annotated frames,
    the telemetry HUD, and process playback keyboard controls.
    """
    print("[Visual Debugger] Debug window thread started.")
    
    # BGR Colors for each car ID
    CAR_COLORS = {
        1: (0, 200, 0),     # Green
        2: (0, 0, 220),     # Red
        3: (240, 50, 50),   # Blue
        4: (0, 140, 240)    # Orange
    }

    # Keep a copy of the last annotated frame to draw "PAUSED" on without modifying original
    last_frame_to_render = None

    while True:
        # 1. Safe state retrieval
        with state_lock:
            if not shared_state.get("game_running", True):
                break
            raw_frame = shared_state.get("latest_frame")
            corners, ids = shared_state.get("latest_corners_ids", (None, None))
            paused = shared_state.get("paused", False)
            frame_delay = shared_state.get("frame_delay", 200)
            
            # Take a snapshot of player metrics to avoid size changes or lock contention during rendering
            players_snapshot = {}
            for car_id, p in shared_state.get("players", {}).items():
                players_snapshot[car_id] = {
                    "name": p.name,
                    "x": p.x,
                    "y": p.y,
                    "rotation": p.rotation,
                    "position": p.position
                }

        # If no frame has been read yet, wait for the vision thread to initialize
        if raw_frame is None:
            time.sleep(0.05)
            continue

        # 2. Render frame annotation
        if not paused or last_frame_to_render is None:
            frame = raw_frame.copy()

            # Draw standard ArUco markers
            if corners is not None and ids is not None:
                cv2.aruco.drawDetectedMarkers(frame, corners, ids)

            # Draw custom overlays for each player
            for car_id, p_info in players_snapshot.items():
                color = CAR_COLORS.get(car_id, (0, 255, 255))
                center_x, center_y = int(p_info["x"]), int(p_info["y"])
                angle = p_info["rotation"]

                # A. Center point
                cv2.circle(frame, (center_x, center_y), 4, (0, 255, 255), -1)

                # B. Heading Vector Arrow
                # Estimate a side length from the corners if available to keep arrow scale proportional
                arrow_len = 50  # default fallback
                if corners is not None and ids is not None:
                    # Search for this car's index in the detected ids
                    idx = -1
                    for k, val in enumerate(ids.flatten()):
                        if int(val) == car_id:
                            idx = k
                            break
                    if idx != -1:
                        corners_array = corners[idx][0]
                        dx = corners_array[1][0] - corners_array[0][0]
                        dy = corners_array[1][1] - corners_array[0][1]
                        arrow_len = int(math.sqrt(dx**2 + dy**2) * 1.5)

                end_x = int(center_x + arrow_len * math.cos(angle))
                end_y = int(center_y - arrow_len * math.sin(angle))
                cv2.arrowedLine(frame, (center_x, center_y), (end_x, end_y), color, 2, tipLength=0.25)

                # C. Tag label above car
                angle_deg = math.degrees(angle)
                lbl = f"ID:{car_id} ({center_x},{center_y}) {angle_deg:.0f} deg"
                cv2.putText(frame, lbl, (center_x - 45, center_y - 25), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 3, cv2.LINE_AA)
                cv2.putText(frame, lbl, (center_x - 45, center_y - 25), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.38, color, 1, cv2.LINE_AA)

            last_frame_to_render = frame
        else:
            # Use last static frame but apply a blinking paused banner
            frame = last_frame_to_render.copy()
            height, width = frame.shape[:2]
            if int(time.time() * 2) % 2 == 0:
                cv2.rectangle(frame, (width // 2 - 100, height // 2 - 35), (width // 2 + 100, height // 2 + 15), (0, 0, 0), -1)
                cv2.rectangle(frame, (width // 2 - 100, height // 2 - 35), (width // 2 + 100, height // 2 + 15), (0, 0, 255), 2)
                cv2.putText(frame, "PAUSED", (width // 2 - 60, height // 2 + 3), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2, cv2.LINE_AA)

        # 3. Draw Telemetry HUD Panel Overlay (Top-Left Corner)
        hud_x, hud_y = 15, 15
        hud_w, hud_h = 360, 45 + 30 * max(1, len(players_snapshot)) + 15
        
        # Transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), (15, 15, 15), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
        
        # Panel border & headers
        cv2.rectangle(frame, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), (0, 255, 255), 2)
        cv2.putText(frame, "REAL-TIME CAR TELEMETRY", (hud_x + 15, hud_y + 25), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.line(frame, (hud_x + 10, hud_y + 35), (hud_x + hud_w - 10, hud_y + 35), (100, 100, 100), 1, cv2.LINE_AA)

        # Telemetry list
        if not players_snapshot:
            cv2.putText(frame, "NO PLAYERS DETECTED", (hud_x + 15, hud_y + 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
        else:
            row_y = hud_y + 60
            for car_id, p_info in sorted(players_snapshot.items()):
                color = CAR_COLORS.get(car_id, (0, 255, 255))
                angle_deg = math.degrees(p_info["rotation"])
                txt = f"Car {car_id:02d} | Pos: ({p_info['x']:3d}, {p_info['y']:3d}) | Rot: {angle_deg:+.1f} deg"
                cv2.putText(frame, txt, (hud_x + 15, row_y), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1, cv2.LINE_AA)
                row_y += 30

        # 4. Draw Status Control Bar at bottom
        height, width = frame.shape[:2]
        status_bar_h = 35
        status_overlay = frame.copy()
        cv2.rectangle(status_overlay, (0, height - status_bar_h), (width, height), (10, 10, 10), -1)
        cv2.addWeighted(status_overlay, 0.85, frame, 0.15, 0, frame)
        cv2.line(frame, (0, height - status_bar_h), (width, height - status_bar_h), (80, 80, 80), 1, cv2.LINE_AA)
        
        fps_val = 1000.0 / frame_delay
        status_str = f"SPEED: {fps_val:.1f} FPS ({frame_delay}ms) | STATE: {'PAUSED' if paused else 'PLAYING'} | Controls: [Space] Play/Pause  [+] Slower  [-] Faster  [q] Quit"
        cv2.putText(frame, status_str, (15, height - 12), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (220, 220, 220), 1, cv2.LINE_AA)

        # 5. Display the frame
        cv2.imshow("Debug Vision", frame)
        
        # 6. Capture keypresses
        wait_time = 50 if paused else frame_delay
        key = cv2.waitKey(wait_time) & 0xFF
        
        if key == ord(' '):
            with state_lock:
                shared_state["paused"] = not shared_state.get("paused", False)
                print(f"[Visual Debugger] Playback {'paused' if shared_state['paused'] else 'resumed'}.")
        elif key == ord('+') or key == ord('='):
            with state_lock:
                shared_state["frame_delay"] = min(2000, shared_state.get("frame_delay", 200) + 50)
                print(f"[Visual Debugger] Delay increased to {shared_state['frame_delay']}ms ({1000.0/shared_state['frame_delay']:.1f} FPS).")
        elif key == ord('-') or key == ord('_'):
            with state_lock:
                shared_state["frame_delay"] = max(10, shared_state.get("frame_delay", 200) - 50)
                print(f"[Visual Debugger] Delay decreased to {shared_state['frame_delay']}ms ({1000.0/shared_state['frame_delay']:.1f} FPS).")
        elif key == ord('q') or key == 27:  # 'q' or ESC
            with state_lock:
                shared_state["game_running"] = False
            break

    cv2.destroyAllWindows()
    print("[Visual Debugger] Debug window thread finished.")
