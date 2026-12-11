import base64
import threading
import time

from arduino.app_utils import App
from arduino.app_utils.image import compress_to_jpeg
from arduino.app_bricks.web_ui import WebUI
from arduino.app_peripherals.camera import Camera, CameraError

# HTTPS: browsers only allow the folder picker in a secure context
ui = WebUI(use_tls=True)

# --------------------------------------------------------------------------- #
# Background thread: stream webcam frames to the browser
# --------------------------------------------------------------------------- #

def camera_loop():
    """Continuously read frames from the webcam and stream them to the UI."""
    try:
        camera = Camera(0, resolution=(640, 480), fps=30)
        camera.start()
    except CameraError as e:
        print(f"Webcam-Fehler: {e}")
        # Repeat: the web server may not be up yet and browsers can connect later
        while True:
            ui.send_message("webcam_error", {"message": "Webcam nicht gefunden (Index 0)"})
            time.sleep(1)

    # stream() throttles to the configured fps and skips failed reads
    for frame in camera.stream():
        jpg = compress_to_jpeg(frame, quality=85)
        if jpg is not None:
            ui.send_message("frame", {"image": base64.b64encode(jpg).decode('utf-8')})


threading.Thread(target=camera_loop, daemon=True).start()

App.run()
