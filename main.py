import cv2
import mediapipe as mp
import serial
import time

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# --- Change 'COM3' to your actual Arduino port ---
# Windows: 'COM3', 'COM4', etc.
# Linux/macOS: '/dev/ttyUSB0' or '/dev/ttyACM0'
arduino = serial.Serial('COM11', 9600, timeout=1)
time.sleep(2)  # wait for Arduino to reset after serial connect

def is_finger_extended(landmarks, tip_id, pip_id):
    return landmarks[tip_id].y < landmarks[pip_id].y

def is_yo_sign(landmarks):
    index_up  = is_finger_extended(landmarks, 8,  6)
    middle_up = is_finger_extended(landmarks, 12, 10)
    ring_up   = is_finger_extended(landmarks, 16, 14)
    pinky_up  = is_finger_extended(landmarks, 20, 18)
    return index_up and pinky_up and not middle_up and not ring_up

def main():
    cap = cv2.VideoCapture(0)
    last_state = None  # track state to avoid spamming serial

    with mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    ) as hands:

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            detected = False

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    detected = is_yo_sign(hand_landmarks.landmark)

            # Only send serial if state changed (avoid flooding Arduino)
            if detected != last_state:
                arduino.write(b'1' if detected else b'0')
                last_state = detected

            if detected:
                cv2.putText(frame, "", (30, 80),
                            cv2.FONT_HERSHEY_DUPLEX, 2.5,
                            (0, 255, 100), 4, cv2.LINE_AA)
                cv2.rectangle(frame, (0, 0),
                              (frame.shape[1], frame.shape[0]),
                              (0, 255, 100), 6)
            else:
                cv2.putText(frame, "", (30, 80),
                            cv2.FONT_HERSHEY_DUPLEX, 1.2,
                            (60, 60, 255), 2, cv2.LINE_AA)

            cv2.namedWindow("RTTFM", cv2.WINDOW_NORMAL)
            cv2.setWindowProperty("RTTFM", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
            cv2.imshow("RTTFM", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    arduino.close()

if __name__ == "__main__":
    main()