import cv2
import keyboard
import mouse
from ultralytics import YOLO

model = YOLO("yolo11m-pose.pt")

cap = cv2.VideoCapture(0)
cap.set(3, 1920)
cap.set(4, 1080)

# ✅ สร้างหน้าต่างครั้งเดียว
cv2.namedWindow("YOLO Pose Control", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("YOLO Pose Control", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_NORMAL)  # กันเผลอเต็มจอ
cv2.resizeWindow("YOLO Pose Control", 960, 540)  # หรือ 1280, 720


current_key = None
hold_f = False
hold_space = False

next_click_right = False
hand_was_up = False

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w, _ = frame.shape

    # ───────────────────────
    # เส้นแบ่งพื้นที่
    # ───────────────────────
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

    # ───────────────────────
    # YOLO Pose
    # ───────────────────────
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

        ddk = kp[0]   # keypoints ของคนแรก
        found_keypoints = True

        # หัว (nose = index 0)
        nose = ddk[0]
        head_x, head_y = int(nose[0]), int(nose[1])

        # มือ L / R
        left_hand = (int(ddk[9][0]), int(ddk[9][1]))
        right_hand = (int(ddk[10][0]), int(ddk[10][1]))

        # Mark จุด
        cv2.circle(frame, (head_x, head_y), 10, (0, 0, 255), -1)
        cv2.circle(frame, left_hand, 10, (0, 255, 0), -1)
        cv2.circle(frame, right_hand, 10, (0, 255, 0), -1)

    # ───────────────────────
    # ถ้าไม่เจอคน
    # ───────────────────────
    if not found_keypoints:
        keyboard.release('a')
        keyboard.release('d')
        keyboard.release('f')
        keyboard.release('space')
        current_key = None
        hold_f = False
        hold_space = False
        hand_was_up = False
        next_click_right = False

        cv2.putText(frame, "No person detected", (50, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

        # ✅ แสดงผลด้วยขนาดเดียวกันเสมอ
        preview = cv2.resize(frame, (960, 540))
        cv2.imshow("YOLO Pose Control", preview)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        continue

    # ───────────────────────
    # Trigger zone 0–15% หรือ 85–100% = เตรียมคลิกขวา
    # ───────────────────────
    def in_trigger_zone(x):
        return x < col_15 or x > col_85

    if left_hand or right_hand:
        if (left_hand and in_trigger_zone(left_hand[0])) or (right_hand and in_trigger_zone(right_hand[0])):
            next_click_right = True
            cv2.putText(frame, "Right-click READY", (50, 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

    # ───────────────────────
    # ควบคุม A / D ด้วยตำแหน่งหัว
    # ───────────────────────
    if head_x is not None:
        if head_x < left_end:
            if current_key != 'd':
                keyboard.release('a')
                keyboard.press('d')
                current_key = 'd'

        elif head_x > right_start:
            if current_key != 'a':
                keyboard.release('d')
                keyboard.press('a')
                current_key = 'a'

        else:
            if current_key is not None:
                keyboard.release('a')
                keyboard.release('d')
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
                mouse.click(button="right")
                next_click_right = False
            else:
                mouse.click(button="left")

        hand_was_up = hand_is_up

    # ───────────────────────
    # มือใกล้กัน → กด F ค้าง
    # ───────────────────────
    if left_hand and right_hand:
        if abs(left_hand[0] - right_hand[0]) < 80:
            if not hold_f:
                keyboard.press('f')
                hold_f = True
        else:
            if hold_f:
                keyboard.release('f')
                hold_f = False

    # ───────────────────────
    # หัวต่ำกว่าครึ่งจอ → Space
    # ───────────────────────
    if head_y is not None:
        if head_y > mid_y:
            if not hold_space:
                keyboard.press('space')
                hold_space = True
        else:
            if hold_space:
                keyboard.release('space')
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
keyboard.release('a')
keyboard.release('d')
keyboard.release('f')
keyboard.release('space')
