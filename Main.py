import cv2
from ultralytics import YOLO

# --- PYNPUT ---
from pynput.keyboard import Controller as KeyController, Key
from pynput.mouse import Controller as MouseController, Button

kbd = KeyController()
mouse = MouseController()

import torch
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = YOLO("yolo11m-pose.pt")

model.to(device)

cap = cv2.VideoCapture(0)
cap.set(3, 1920)
cap.set(4, 1080)

cv2.namedWindow("YOLO Pose Control", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("YOLO Pose Control", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_NORMAL)
cv2.resizeWindow("YOLO Pose Control", 960, 540)

current_key = None
hold_f = False
hold_space = False

next_click_right = False
hand_was_up = False

def release_all():
    """ปล่อยทุกปุ่มเมื่อไม่เจอคน"""
    try:
        kbd.release('a')
        kbd.release('d')
        kbd.release('f')
        kbd.release(Key.space)
    except:  # ป้องกัน error ถ้าปล่อยตอนมันไม่ได้ถูกกด
        pass


while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w, _ = frame.shape

    left_end = int(w * 0.40)
    right_start = int(w * 0.60)
    col_15 = int(w * 0.15)
    col_85 = int(w * 0.85)
    mid_y = h // 2

    cv2.line(frame, (left_end, 0), (left_end, h), (0, 255, 0), 2)
    cv2.line(frame, (right_start, 0), (right_start, h), (0, 255, 0), 2)
    cv2.line(frame, (col_15, 0), (col_15, h), (0, 255, 255), 2)
    cv2.line(frame, (col_85, 0), (col_85, h), (0, 255, 255), 2)
    cv2.line(frame, (0, mid_y), (w, mid_y), (255, 0, 0), 2)

    # ส่ง frame ไปยัง device ถ้าใช้ torch tensor
    # YOLO ultralytics รองรับ numpy บน CPU เท่านั้น ถ้าใช้ GPU ให้ใช้ torch tensor
    if device.type == 'cuda':
        frame_tensor = torch.from_numpy(frame).to(device)
        results = model.predict(frame_tensor, verbose=False)
    else:
        results = model.predict(frame, verbose=False)

    head_x = head_y = None
    left_hand = None
    right_hand = None

    found_keypoints = False

    for r in results:
        if r.keypoints is None:
            continue

        kp = r.keypoints.xy
        if kp is None or len(kp) == 0:
            continue

        ddk = kp[0]
        found_keypoints = True

        # หัว
        nose = ddk[0]
        head_x, head_y = int(nose[0]), int(nose[1])

        # มือซ้าย / ขวา
        left_hand = (int(ddk[9][0]), int(ddk[9][1]))
        right_hand = (int(ddk[10][0]), int(ddk[10][1]))

        cv2.circle(frame, (head_x, head_y), 10, (0, 0, 255), -1)
        cv2.circle(frame, left_hand, 10, (0, 255, 0), -1)
        cv2.circle(frame, right_hand, 10, (0, 255, 0), -1)

    # ───────────────────────
    # ไม่เจอคน → reset
    # ───────────────────────
    if not found_keypoints:
        release_all()
        current_key = None
        hold_f = False
        hold_space = False
        hand_was_up = False
        next_click_right = False

        cv2.putText(frame, "No person detected", (50, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

        preview = cv2.resize(frame, (960, 540))
        cv2.imshow("YOLO Pose Control", preview)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        continue

    # ───────────────────────
    # โซนเตรียมคลิกขวา
    # ───────────────────────
    def in_trigger_zone(x):
        return x < col_15 or x > col_85

    if (left_hand and in_trigger_zone(left_hand[0])) or (right_hand and in_trigger_zone(right_hand[0])):
        next_click_right = True
        cv2.putText(frame, "Right-click READY", (50, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

    # ───────────────────────
    # ซ้าย/ขวา → A / D
    # ───────────────────────
    if head_x is not None:
        if head_x < left_end:
            if current_key != 'd':
                kbd.release('a')
                kbd.press('d')
                current_key = 'd'

        elif head_x > right_start:
            if current_key != 'a':
                kbd.release('d')
                kbd.press('a')
                current_key = 'a'

        else:
            if current_key is not None:
                kbd.release('a')
                kbd.release('d')
                current_key = None

    # ───────────────────────
    # ยกมือเหนือหัว → คลิก
    # ───────────────────────
    if head_y is not None and left_hand and right_hand:
        left_up = left_hand[1] < head_y
        right_up = right_hand[1] < head_y
        hand_is_up = left_up or right_up

        if hand_is_up and not hand_was_up:
            if next_click_right:
                mouse.click(Button.right)
                next_click_right = False
            else:
                mouse.click(Button.left)

        hand_was_up = hand_is_up

    # ───────────────────────
    # มือใกล้กัน → กด F
    # ───────────────────────
    if left_hand and right_hand:
        if abs(left_hand[0] - right_hand[0]) < 80:
            if not hold_f:
                kbd.press('f')
                hold_f = True
        else:
            if hold_f:
                kbd.release('f')
                hold_f = False

    # ───────────────────────
    # หัวต่ำครึ่งจอ → Space
    # ───────────────────────
    if head_y is not None:
        if head_y > mid_y:
            if not hold_space:
                kbd.press(Key.space)
                hold_space = True
        else:
            if hold_space:
                kbd.release(Key.space)
                hold_space = False

    # ───────────────────────
    # แสดงผล
    # ───────────────────────
    preview = cv2.resize(frame, (960, 540))
    cv2.imshow("YOLO Pose Control", preview)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ───────────────────────────
# Cleanup
# ───────────────────────────
cap.release()
cv2.destroyAllWindows()
release_all()
