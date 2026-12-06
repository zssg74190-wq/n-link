import cv2
import numpy as np
from ultralytics import YOLO
import serial
import time
from collections import deque
from statistics import median

SERIAL_PORT = 'COM3'
BAUD_RATE = 115200
CONF = 0.4
IMG_SIZE = 320
BUFFER_SIZE = 5
MIN_AREA_FRAC = 0.03
MAX_AREA_FRAC = 0.60
KP, KI, KD = 0.6, 0.08, 0.15
OUT_LIM = 180
INT_LIM = 400
D_LP = 0.7
SEND_INTERVAL = 0.05


class PID:
    def __init__(self, kp, ki, kd, out_lim=OUT_LIM, int_lim=INT_LIM, d_lp=D_LP):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.out_lim = out_lim
        self.int_lim = int_lim
        self.d_lp = d_lp
        self.reset()

    def reset(self):
        self.integral = 0.0
        self.prev_meas = 0.0
        self.d_filt = 0.0
        self.t = time.time()

    def update(self, error, measurement):
        now = time.time()
        dt = max(now - self.t, 0.005)
        self.t = now

        # Integral clamping
        self.integral = np.clip(self.integral + error * dt, -self.int_lim, self.int_lim)

        # Derivative on measurement + LP filter
        d_raw = (self.prev_meas - measurement) / dt
        self.d_filt = self.d_lp * self.d_filt + (1 - self.d_lp) * d_raw
        self.prev_meas = measurement

        out = self.kp * error + self.ki * self.integral + self.kd * self.d_filt

        # Back-calculation: stop integrating while saturated
        if out > self.out_lim or out < -self.out_lim:
            self.integral -= error * dt

        return int(np.clip(out, -self.out_lim, self.out_lim))


def find_camera():
    for i in range(5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                print(f"[OK] Camera {i}: {w}x{h}")
                cap.release()
                return i
            cap.release()
    return 0


model = YOLO('yolov8n.pt')
cam_idx = find_camera()
cap = cv2.VideoCapture(cam_idx)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

try:
    arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print(f"[OK] Serial: {SERIAL_PORT}")
except serial.SerialException:
    arduino = None
    print("[WARN] Serial unavailable")

locked = False
buffer = deque(maxlen=BUFFER_SIZE)
pid_x = PID(KP, KI, KD)
pid_y = PID(KP, KI, KD)
last_send = 0


def reticle(frame, cx, cy, color):
    d, t = 20, 1
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        x, y = cx + sx * d, cy + sy * d
        cv2.line(frame, (x, y), (x - sx * 10, y), color, t)
        cv2.line(frame, (x, y), (x, y - sy * 10), color, t)
    cv2.circle(frame, (cx, cy), 2, color, -1)


while True:
    ret, frame = cap.read()
    if not ret:
        break
    h, w, _ = frame.shape
    cx, cy = w // 2, h // 2
    fa = h * w

    results = model(frame, stream=True, verbose=False, conf=CONF, imgsz=IMG_SIZE)
    best = None
    best_area = 0
    for r in results:
        for box in r.boxes:
            if int(box.cls) != 0:
                continue
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            a = (x2 - x1) * (y2 - y1)
            if MIN_AREA_FRAC < a / fa < MAX_AREA_FRAC and a > best_area:
                best_area = a
                best = (x1, y1, x2, y2)

    if best:
        x1, y1, x2, y2 = best
        tx, ty = (x1 + x2) // 2, (y1 + y2) // 2
        buffer.append((tx, ty))
        if len(buffer) >= BUFFER_SIZE:
            tx = int(median(p[0] for p in buffer))
            ty = int(median(p[1] for p in buffer))

        color = (0, 0, 255) if locked else (0, 255, 0)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2 if locked else 1)
        cv2.drawMarker(frame, (tx, ty), color, cv2.MARKER_CROSS, 15, 1)

        if locked:
            cv2.putText(frame, "LOCKED", (x1, y1 - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            if arduino and arduino.is_open and time.time() - last_send >= SEND_INTERVAL:
                cmd_x = pid_x.update(tx - cx, tx)
                cmd_y = pid_y.update(ty - cy, ty)
                arduino.write(f"{cmd_x} {cmd_y}\n".encode())
                arduino.flush()
                last_send = time.time()
        else:
            cv2.putText(frame, "SCANNING", (x1, y1 - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            pid_x.reset()
            pid_y.reset()
    else:
        if locked:
            pid_x.reset()
            pid_y.reset()

    reticle(frame, cx, cy, (255, 255, 255))
    sc = (0, 0, 255) if locked else (0, 255, 0)
    cv2.putText(frame, "N-LINK", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, sc, 2)
    cv2.rectangle(frame, (10, 10), (w - 10, h - 10), (100, 100, 100), 1)
    cv2.imshow("N-LINK", frame)

    k = cv2.waitKey(1) & 0xFF
    if k == ord(' '):
        locked = not locked
        pid_x.reset()
        pid_y.reset()
        buffer.clear()
    if k == ord('q'):
        break

cap.release()
if arduino:
    arduino.close()
cv2.destroyAllWindows()
