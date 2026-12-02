from flask import Flask, render_template, Response
from picamera2 import Picamera2
import cv2
import time
import atexit
app = Flask(__name__)
# Picamera2 초기화(글로벌)
picam2 = Picamera2()
# 해상도는필요에따라변경하세요(예: (1280,720))
preview_config= picam2.create_preview_configuration({"size": (640, 480)})
picam2.configure(preview_config)
picam2.start()
time.sleep(1)  # 카메라워밍업
# 프로그램종료시카메라정리
def cleanup():
try:
picam2.stop()
except Exception:
pass
atexit.register(cleanup)
def generate_frames():
"""프레임을JPEG로인코딩하여MJPEG 스트림을만드는제너레이터."""
while True:
# numpy배열로프레임얻기(Picamera2는보통RGB 반환)
frame = picam2.capture_array()

# OpenCV는기본BGR을기대하므로필요하면변환
try:
frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
except Exception:
# 만약이미BGR이면변환실패할수있으므로무시
pass 
# JPEG로인코딩
ret, jpeg = cv2.imencode('.jpg', frame)
if not ret:
continue
# multipart 형식으로바이트스트림생성
yield (b'--frame\r\n'
b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
@app.route('/')
def index():
"""웹페이지(HTML) 렌더링"""
return render_template('index.html')
@app.route('/video_feed')
def video_feed():
"""비디오스트림엔드포인트—브라우저의<imgsrc="/video_feed"> 로사용"""
return Response(generate_frames(),
mimetype='multipart/x-mixed-replace; boundary=frame')
if __name__ == '__main__’:
app.run(host='0.0.0.0', port=5000, threaded=True)
