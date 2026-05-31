# Detección de Objetos en Tiempo Real con YOLOv8

Este proyecto utiliza **YOLOv8** (mediante la librería `ultralytics`) y **OpenCV** para realizar la detección de objetos (como personas, vehículos, etc.) en videos o cámaras en tiempo real.

El proyecto está configurado para ejecutarse en CPU e incluye una optimización de "recorte central inteligente" para mejorar el rendimiento de procesamiento al analizar solo la zona de interés de la imagen.

## Requisitos Previos

Se recomienda utilizar un entorno virtual de Python (`.venv`) para no ensuciar las librerías globales de tu sistema.

1. **Crear el entorno virtual** (si no lo tienes):
   ```bash
   python -m venv .venv
   ```

2. **Activar el entorno virtual**:
   - En Linux/macOS:
     ```bash
     source .venv/bin/activate
     ```
   - En Windows:
     ```bash
     .venv\Scripts\activate
     ```

3. **Instalar dependencias**:
   Instala OpenCV y Ultralytics dentro de tu entorno virtual:
   ```bash
   pip install opencv-python ultralytics
   ```

## Cómo usarlo

1. Abre el archivo `main.py` y asegúrate de configurar la fuente de video que deseas usar.
   - Puede ser la ruta a un video local (ej. `ruta_video = "/ruta/a/mi/video.mp4"`)
   - O puedes configurarlo para usar la cámara de tu celular a través de una aplicación IP Webcam (ej. `cap = cv2.VideoCapture("http://192.168.1.X:8080/video")`).
2. Ejecuta el script:
   ```bash
   python main.py
   ```
3. Presiona la tecla **`q`** en la ventana de video para detener el análisis y cerrar el programa.

## Notas importantes
- El archivo del modelo `yolov8s.pt` no se incluye en el repositorio por su tamaño. La librería `ultralytics` lo descargará automáticamente la primera vez que ejecutes el programa.
