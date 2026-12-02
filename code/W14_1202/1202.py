import time
from picamera2 import Picamera2


def capture_image():
    # Create Picamera2 object
    picam2 = Picamera2()

    # Configure camera for preview
    camera_config = picam2.create_preview_configuration()
    picam2.configure(camera_config)

    # Start camera and allow auto-exposure/auto-white-balance to settle
    picam2.start()
    time.sleep(2)

    # Capture still image
    print("Capturing image...")
    picam2.capture_file("test_image.jpg")
    print("Saved test_image.jpg")


if __name__ == "__main__":
    capture_image()

# from picamera2 import picamera2
# import time
# def capture_image():
#     # Picamera2 OBJECT CREATE
#     picam2 = Picamera2()

#     # CONFIGURE SETTING
#     # SETTING FOR CARERA PREVIEW 
#     camera_config = picam2.create_preview_configureation()
#     picam2.comfigure(camera_config)

#     # CAMERA START
#     picam2.start()

#     # 
#     time.sleep(2)

#     # STILL IMAGE CAPTURE & 
#     print("image capture....")
#     picame2.capture_file("test_image.jpg")
#     print("test_image.jpg SAVE")

# if __name__ == "__main__":
#     capture_image()