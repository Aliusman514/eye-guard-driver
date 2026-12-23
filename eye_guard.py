import cv2
import mediapipe as mp
import math
import time
import threading
import subprocess
from collections import deque

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

EAR_THRESHOLD = 0.21
DROWSY_TIME = 1.0
FACE_STILL_TIME = 3.0
FACE_MOVE_THRESHOLD = 15

alarm_running = False
face_still_alert = False


def eye_aspect_ratio(landmarks, eye_indices, fw, fh):
    pts = [(landmarks[i].x * fw, landmarks[i].y * fh) for i in eye_indices]
    v1 = math.hypot(pts[1][0] - pts[5][0], pts[1][1] - pts[5][1])
    v2 = math.hypot(pts[2][0] - pts[4][0], pts[2][1] - pts[4][1])
    h = math.hypot(pts[0][0] - pts[3][0], pts[0][1] - pts[3][1])
    return (v1 + v2) / (2 * h) if h else 0


def loud_alarm():
    """EXTRA LOUD alarm - 4 sounds + continuous beeps"""
    global alarm_running
    sounds = [
        '/System/Library/Sounds/Sosumi.aiff',
        '/System/Library/Sounds/Ping.aiff',
        '/System/Library/Sounds/Glass.aiff',
        '/System/Library/Sounds/Funk.aiff',
    ]
    while alarm_running:
        for s in sounds:
            if not alarm_running:
                break
            try:
                subprocess.run(['afplay', '-v', '2.0', s], check=False, timeout=1)
            except:
                pass
        # Extra beep pattern (spam beeps)
        if alarm_running:
            try:
                subprocess.run(['afplay', '-v', '2.0',
                                '/System/Library/Sounds/Tink.aiff'],
                               check=False, timeout=1)
            except:
                pass


def play_soft_alert():
    try:
        subprocess.Popen(['afplay', '/System/Library/Sounds/Tink.aiff'])
    except:
        pass


def main():
    global alarm_running, face_still_alert

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not opened!")
        return

    print("EYE GUARD FOR DRIVERS - LOUD ALARM + FACE MOVEMENT CHECK")
    print("Q dabao quit ke liye")

    eyes_closed_start = None
    history = deque(maxlen=6)
    alarm_thread = None

    last_face_center = None
    face_still_start = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        fh, fw, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        status = "NO FACE"
        color = (0, 0, 255)
        ear = 0

        if results.multi_face_landmarks:
            lm = results.multi_face_landmarks[0].landmark

            le = eye_aspect_ratio(lm, LEFT_EYE, fw, fh)
            re = eye_aspect_ratio(lm, RIGHT_EYE, fw, fh)
            ear = (le + re) / 2.0

            nose = lm[1]
            cx, cy = int(nose.x * fw), int(nose.y * fh)

            if last_face_center is None:
                last_face_center = (cx, cy)
                face_still_start = time.time()
            else:
                dx = cx - last_face_center[0]
                dy = cy - last_face_center[1]
                movement = math.hypot(dx, dy)

                if movement > FACE_MOVE_THRESHOLD:
                    last_face_center = (cx, cy)
                    face_still_start = time.time()
                    face_still_alert = False

            if face_still_start is not None:
                still_dur = time.time() - face_still_start
                if still_dur >= FACE_STILL_TIME and not alarm_running:
                    if not face_still_alert:
                        face_still_alert = True
                        play_soft_alert()

            if ear < EAR_THRESHOLD:
                if eyes_closed_start is None:
                    eyes_closed_start = time.time()
                dur = time.time() - eyes_closed_start
                status = f"EYES CLOSED: {dur:.1f}s"
                color = (0, 165, 255)

                if dur >= DROWSY_TIME:
                    status = "WAKE UP! DROWSINESS!"
                    color = (0, 0, 255)

                    if not alarm_running:
                        alarm_running = True
                        alarm_thread = threading.Thread(target=loud_alarm, daemon=True)
                        alarm_thread.start()
            else:
                if eyes_closed_start is not None:
                    dur = time.time() - eyes_closed_start
                    if dur >= 0.3:
                        ts = time.strftime("%H:%M:%S")
                        history.append(f"{ts} -> {dur:.1f}s")
                eyes_closed_start = None

                if alarm_running:
                    alarm_running = False
                    time.sleep(0.5)

                if not face_still_alert:
                    status = "SAFE - EYES OPEN"
                    color = (0, 255, 0)

            cv2.putText(frame, f"EAR: {ear:.3f}", (20, fh - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            if face_still_start is not None:
                still_dur = time.time() - face_still_start
                cv2.putText(frame, f"Still: {still_dur:.1f}s", (20, fh - 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 0), 2)

        if face_still_alert and not alarm_running:
            cv2.putText(frame, "MOVE YOUR FACE!", (fw // 2 - 180, fh // 2 + 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 165, 255), 3)

        cv2.rectangle(frame, (0, 0), (fw, 55), (0, 0, 0), -1)
        cv2.putText(frame, status, (15, 38),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

        panel_w = 240
        cv2.rectangle(frame, (fw - panel_w, 55), (fw, fh), (25, 25, 25), -1)
        cv2.putText(frame, "EYE CLOSE HISTORY", (fw - panel_w + 10, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        for i, item in enumerate(history):
            y = 115 + i * 30
            cv2.putText(frame, item, (fw - panel_w + 10, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 1)

        if alarm_running:
            cv2.rectangle(frame, (0, 0), (fw - 1, fh - 1), (0, 0, 255), 10)
            cv2.putText(frame, "DROWSY!", (fw // 2 - 100, fh // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 0, 255), 4)

        cv2.imshow('Eye Guard for Drivers', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    alarm_running = False
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()