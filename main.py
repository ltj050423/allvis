# stream_server.py
from flask import Flask, Response, request, render_template, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
is_arduino_available = bool
is_picamera2_available = bool
try:
    from picamera2 import Picamera2 #only imports on raspberry pi.
except:
    is_picamera2_available = False
try:
    import serial
except:
    is_serial_available = False
import io
import time
import threading
import cv2
import subprocess
import os
from dotenv import load_dotenv
from pathlib import Path

Env_Path = Path(__file__).parent / ".env"
load_dotenv(Env_Path)  

app = Flask(__name__) #create flask object.
'''
app.secret_key = os.environ["SECRET_KEY"]

USERS = { os.environ["CAM_USER"]: os.environ["CAM_PASS_HASH"]}
'''
def read_temp():
    with open("/sys/class/thermal/thermal_zone0/temp") as f:
        return int(f.read()) / 1000 

def choose_camera():
    all_cameras = subprocess.run({"rpicam-hello", "--list-cameras"} ,capture = True, text = True)
    global all_cameras_list
    all_cameras_list = list()
    all_cameras_list = all_cameras.splitlines()
    for j,k in enumerate(all_cameras_list):
        print(f"{j} : {k}")
    user_input = int(input("your camera choice: "))


    #---not completed


picam2 = Picamera2() #create Picamera object.
config = picam2.create_video_configuration(
    main={
        "size": (1536, 864),
          "format": "RGB888"
        }) #currently fixed to specific resolution. needs to be fixed later.

try:
    arduino = serial.Serial(
        port = "/dev/ttyACM0",
        baudrate=9600,
        timeout=0.2
    )

except:
    is_arduino_available = False

try:    
    picam2.configure(config)#configure Picamera object.
    picam2.start() #start Picamera object.
    
except:
    print("camera resetting failed.")
    pass

lock = threading.Lock()

def generate_frames(): #capture frame with camera and converts to jpg.
    while True:
        with lock:
            frame = picam2.capture_array() #picam에서 캡쳐.
        
        current_time = time.strftime("%H:%M:%S")
        cv2.putText(frame, f"{current_time}", (5, 40), cv2.FONT_HERSHEY_PLAIN, 3 ,(255,255,255), 2)

        current_hardware_temp = subprocess.run(["vcgencmd", "measure_temp"], capture_output=True, text=True)
        current_hardware_temp = current_hardware_temp.stdout
        cv2.putText(frame, f"{current_hardware_temp}",(5, 100), cv2.FONT_HERSHEY_PLAIN, 3 ,(255,255,255), 2)

        # JPEG 인코딩
        ret, jpeg = cv2.imencode('.jpg', frame)
        if not ret:
            continue

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n'
        )

@app.route('/stream')
def stream():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/pan/<direction>')
def pan_control(direction):
    commands = {"left" : "-90\n", "right" : "+90\n"}
    if direction in commands:
        arduino.write(commands[direction].encode())
        return f"OK: {direction}"
    else:
        return "unknown command", 400

if __name__ == '__main__':
    if is_picamera2_available == False:
        print("library picamera2 not available.")
    if is_serial_available == False:
        print("library serial not available.")
    print("http://100.103.234.97:8083") #need to change to dynamic link later
    app.run(host='0.0.0.0', port=8083, threaded=True)


