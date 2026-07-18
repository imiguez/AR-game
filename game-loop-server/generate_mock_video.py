import cv2
import numpy as np
import math
import os
import shutil

def generate_video():
    # Path to the uploaded image
    img_path = "/home/imiguez/.gemini/antigravity-cli/brain/814e97bf-208f-4611-abd0-537f84690f76/.user_uploaded/uploaded_media_1783979420003.png"
    
    # Check if the image exists
    if not os.path.exists(img_path):
        print(f"Error: Base image not found at '{img_path}'.")
        return
        
    # Read the base image
    base_img = cv2.imread(img_path)
    height, width = base_img.shape[:2]
    
    # We will create a clean background by painting over the hand-drawn cars and arrows
    # with the background color [18, 18, 18]
    bg_color = (18, 18, 18)
    clean_bg = base_img.copy()
    
    # Bounding boxes for hand-drawn elements to erase:
    # [x_min, y_min, x_max, y_max]
    erase_boxes = [
        [50, 310, 145, 430],   # Green car region
        [60, 190, 155, 300],   # Red car region
        [160, 100, 280, 190],  # Blue car region
        [310, 50, 420, 140],   # Orange car region
        [130, 420, 240, 480],  # Bottom hand-drawn arrow
        [440, 60, 600, 120]    # Top hand-drawn arrow
    ]
    
    for box in erase_boxes:
        cv2.rectangle(clean_bg, (box[0], box[1]), (box[2], box[3]), bg_color, -1)
        
    # Redraw outer and inner track lines (ellipses) to make them look clean and continuous
    # Outer ellipse (a1=510, b1=242)
    cv2.ellipse(clean_bg, (width // 2, height // 2), (510, 242), 0, 0, 360, (255, 255, 255), 2, cv2.LINE_AA)
    # Inner ellipse (a2=415, b2=172)
    cv2.ellipse(clean_bg, (width // 2, height // 2), (415, 172), 0, 0, 360, (255, 255, 255), 2, cv2.LINE_AA)
    
    # Define VideoWriter
    filename = "video_prueba_aruco.mp4"
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    fps = 30.0
    num_frames = 300  # 10 seconds of video
    out = cv2.VideoWriter(filename, fourcc, fps, (width, height))
    
    # ArUco setup
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    
    # Define the 4 cars: ID, Color (BGR), spacing (phase offset in radians)
    # Spacing of 0.35 radians (about 20 degrees) keeps them in a close group like in the drawing
    cars_config = [
        {"id": 1, "color": (0, 180, 0), "offset": 0.0},       # Green
        {"id": 2, "color": (0, 0, 200), "offset": -0.35},     # Red
        {"id": 3, "color": (220, 0, 0), "offset": -0.70},     # Blue
        {"id": 4, "color": (0, 130, 230), "offset": -1.05}    # Orange
    ]
    
    # Trajectory ellipse parameters (centerline coordinates)
    cx, cy = width // 2, height // 2
    a = (510 + 415) // 2  # 462
    b = (242 + 172) // 2  # 207
    
    car_width, car_height = 70, 40
    marker_size = 32
    
    for frame_idx in range(num_frames):
        # Start with the clean background
        frame = clean_bg.copy()
        
        # Base angle (moves counter-clockwise, completing 1 full lap every 150 frames / 5 seconds)
        base_angle = 2 * math.pi * frame_idx / 150.0
        
        for car in cars_config:
            # Current angle for this car
            t = base_angle + car["offset"]
            
            # Position on ellipse
            x = int(cx + a * math.cos(t))
            y = int(cy - b * math.sin(t))
            
            # Heading tangent vector components
            dx = -a * math.sin(t)
            dy = -b * math.cos(t)
            
            # Heading angle (radians and degrees)
            angle_rad = math.atan2(dy, dx)
            angle_deg = math.degrees(angle_rad)
            
            # Create a localized car image (canvas size 80x80)
            car_canvas = np.zeros((80, 80, 3), dtype=np.uint8)
            
            # Draw car body (centered at (40, 40))
            # Front of the car is facing along positive X-axis (right)
            x1, y1 = 40 - car_width // 2, 40 - car_height // 2
            x2, y2 = 40 + car_width // 2, 40 + car_height // 2
            cv2.rectangle(car_canvas, (x1, y1), (x2, y2), car["color"], -1)
            
            # Draw headlights (front is right)
            cv2.circle(car_canvas, (x2, 40 - car_height // 4), 3, (0, 255, 255), -1)
            cv2.circle(car_canvas, (x2, 40 + car_height // 4), 3, (0, 255, 255), -1)
            
            # Draw taillights (back is left)
            cv2.rectangle(car_canvas, (x1 - 2, 40 - car_height // 3), (x1, 40 - car_height // 6), (0, 0, 255), -1)
            cv2.rectangle(car_canvas, (x1 - 2, 40 + car_height // 6), (x1, 40 + car_height // 3), (0, 0, 255), -1)
            
            # Draw a white quiet zone border around the ArUco marker for contrast
            q_size = marker_size + 6  # 38x38 pixels
            qx1 = 40 - q_size // 2
            qy1 = 40 - q_size // 2
            cv2.rectangle(car_canvas, (qx1, qy1), (qx1 + q_size - 1, qy1 + q_size - 1), (255, 255, 255), -1)

            # Generate and paste ArUco marker
            marker_img = cv2.aruco.generateImageMarker(aruco_dict, car["id"], marker_size)
            marker_bgr = cv2.cvtColor(marker_img, cv2.COLOR_GRAY2BGR)
            
            mx1 = 40 - marker_size // 2
            my1 = 40 - marker_size // 2
            car_canvas[my1:my1+marker_size, mx1:mx1+marker_size] = marker_bgr
            
            # Rotate the car canvas
            # Since OpenCV rotates counter-clockwise and screen Y is down, we negate the angle
            M = cv2.getRotationMatrix2D((40, 40), -angle_deg, 1.0)
            rotated_car = cv2.warpAffine(car_canvas, M, (80, 80))
            
            # Place the rotated car onto the frame
            # The car center is at (x, y)
            rx1 = x - 40
            ry1 = y - 40
            rx2 = rx1 + 80
            ry2 = ry1 + 80
            
            # Clamp placement coordinates within frame bounds
            fx1, fy1 = max(0, rx1), max(0, ry1)
            fx2, fy2 = min(width, rx2), min(height, ry2)
            
            cx1, cy1 = fx1 - rx1, fy1 - ry1
            cx2, cy2 = cx1 + (fx2 - fx1), cy1 + (fy2 - fy1)
            
            if (fx2 > fx1) and (fy2 > fy1):
                # Mask to copy only non-black pixels from the car canvas
                car_crop = rotated_car[cy1:cy2, cx1:cx2]
                mask = np.any(car_crop > 0, axis=-1)
                
                frame_crop = frame[fy1:fy2, fx1:fx2]
                frame_crop[mask] = car_crop[mask]
                frame[fy1:fy2, fx1:fx2] = frame_crop
                
        out.write(frame)
        
    out.release()
    print(f"Video created at: {filename}")
    
    # Copy to game-loop-server folder as well
    try:
        shutil.copy(filename, "game-loop-server/video_prueba_aruco.mp4")
        print("Video copied to game-loop-server/video_prueba_aruco.mp4")
    except Exception as e:
        print(f"Error copying video: {e}")

if __name__ == "__main__":
    generate_video()
