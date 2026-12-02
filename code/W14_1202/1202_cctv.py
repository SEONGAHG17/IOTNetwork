from flask import Flask, render_template, Response
from picamera2 import Picamera2
import cv2
import time
import atexit
app = Flask(__name__)
# Picamera2 init (global)
picam2 = Picamera2()
# size : (ex: (1280,720))
preview_config= picam2.create_preview_configuration({"size": (640, 480)})
picam2.configure(preview_config)
picam2.start()
time.sleep(1)  # camera warmmingup
# program end >> camera end
def cleanup():
    try:
        picam2.stop()
    except Exception:
        pass
atexit.register(cleanup)
def generate_frames():
    """frame JPEG incoding >> make a MJPEG stram  GENERATOR."""
    while True:
        # numpy array (Picamera2 is return RGB. useally)
        frame = picam2.capture_array()

        try:
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        except Exception:
            pass 
        # incoding JPEG
        ret, jpeg = cv2.imencode(".jpg", frame)
        if not ret:
            continue
        # create bytestream format is multipart 
        yield (b"--frame\r\n"b"Content-Type: image/jpeg\r\n\r\n" + jpeg.tobytes() + b"\r\n")  



@app.route('/')
def index():
    """web page (HTML) lendering"""
    return render_template('index.html')
@app.route('/video_feed')
def video_feed():
    """video stream endpoint <imgsrc="/video_feed"> """
    return Response(generate_frames(),
    mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == "__main__":
    app.run(host="192.168.1.116", port=5000, threaded=True)