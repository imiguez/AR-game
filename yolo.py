import cv2
from ultralytics import YOLO

print("Cargando modelo en la CPU...")
# 1. Cargamos el modelo original directamente (usará la CPU por defecto)
modelo = YOLO('yolov8s.pt')

# 2. Abrimos el video (Asegúrate de poner tu ruta correcta)
ruta_video = "/home/imiguez/Vídeos/VID_20260409_093342.mp4" 
cap = cv2.VideoCapture(ruta_video)

# Configuramos la ventana
cv2.namedWindow("Analisis YOLO (CPU)", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Analisis YOLO (CPU)", 400, 600)

while cap.isOpened():
    exito, frame = cap.read()
    if not exito:
        print("Fin del video.")
        break
    
    # --- RECORTE CENTRAL INTELIGENTE ---
    alto, ancho = frame.shape[:2]
    
    # Definimos qué porcentaje del centro queremos conservar (0.6 = 60%)
    # Si a la CPU le cuesta, bajalo a 0.4 o 0.3
    porcentaje = 0.8
    
    nuevo_alto = int(alto * porcentaje)
    nuevo_ancho = int(ancho * porcentaje)
    
    x1 = int((ancho - nuevo_ancho) / 2)
    y1 = int((alto - nuevo_alto) / 2)
    x2 = x1 + nuevo_ancho
    y2 = y1 + nuevo_alto
    
    recorte_central = frame[y1:y2, x1:x2]
    # -----------------------------------

    # 3. Predicción forzada a CPU
    # verbose=False evita que la consola se llene de texto en cada frame
    resultados = modelo.predict(recorte_central, classes=[0, 15], conf=0.5, device='cpu', verbose=False)
    
    # 4. Dibujar y mostrar
    frame_final = resultados[0].plot()
    cv2.imshow("Analisis YOLO (CPU)", frame_final)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
