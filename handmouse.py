
import cv2
import mediapipe as mp
import pyautogui
import time
import math

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
cap = cv2.VideoCapture(0)

screen_w, screen_h = pyautogui.size()

last_click_time = 0
last_close_time = 0

# smoothing
prev_x, prev_y = 0, 0
smooth_factor = 0.08  # kleiner = soepeler

def distance(p1, p2):
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

while True:
    success, frame = cap.read()
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for hand in results.multi_hand_landmarks:
            lm = hand.landmark

            index_tip = lm[8]
            index_pip = lm[6]
            middle_tip = lm[12]
            middle_pip = lm[10]
            thumb_tip = lm[4]
            thumb_ip = lm[3]

            ring_tip = lm[16]

            # vingers
            index_up = index_tip.y < index_pip.y
            middle_up = middle_tip.y < middle_pip.y
            ring_up = ring_tip.y < lm[14].y

            # 👍 duim omhoog detectie
            thumb_up = thumb_tip.y < thumb_ip.y and not index_up and not middle_up

            # ✅ ☝️ muis bewegen (sneller + smoother)
            if index_up and not middle_up:
                target_x = int(index_tip.x * screen_w * 2)
                target_y = int(index_tip.y * screen_h * 2)

                # smoothing
                curr_x = prev_x + (target_x - prev_x) * smooth_factor
                curr_y = prev_y + (target_y - prev_y) * smooth_factor

                pyautogui.moveTo(curr_x, curr_y)
                prev_x, prev_y = curr_x, curr_y

            # ✅ 👍 duim omhoog = klik
            if thumb_up:
                if time.time() - last_click_time > 1:
                    pyautogui.click()
                    last_click_time = time.time()

            # ✅ ✌️ 2 vingers = tab sluiten
            if index_up and middle_up and not ring_up:
                if time.time() - last_close_time > 2:
                    pyautogui.hotkey("ctrl", "w")
                    last_close_time = time.time()

    cv2.imshow("Hand Mouse", frame)

    if cv2.waitKey(1) == 27:
        break


import cv2
import mediapipe as mp
import pyautogui
import time

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
cap = cv2.VideoCapture(0)

screen_w, screen_h = pyautogui.size()

last_click = 0

# ✅ jouw nieuwe systeem
open_hand_seen = False
open_time = 0

while True:
    success, frame = cap.read()
    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for hand in results.multi_hand_landmarks:
            lm = hand.landmark

            # vingers
            index_up = lm[8].y < lm[6].y
            middle_up = lm[12].y < lm[10].y
            ring_up = lm[16].y < lm[14].y
            pinky_up = lm[20].y < lm[18].y
            thumb_up = lm[4].y < lm[3].y

            # ✅ MUIS
            x = int(lm[8].x * screen_w)
            y = int(lm[8].y * screen_h)
            pyautogui.moveTo(x, y)

            # ✅ KLIK (duim omhoog)
            if thumb_up and not index_up:
                if time.time() - last_click > 1:
                    pyautogui.click()
                    last_click = time.time()

            # ✅ OPEN HAND (alle vingers omhoog)		
            open_hand = (index_up + middle_up + ring_up + pinky_up) >= 4					
           


            if open_hand:
                open_hand_seen = True
                open_time = time.time()
                print("open hand")

            # ✅ VUIST
            fist = (index_up + middle_up + ring_up + pinky_up) <= 1
            
            # ✅ TERUG (open → vuist)
            if open_hand_seen and fist:
                if time.time() - open_time < 2:
                    print("TERUG ✅")
                    pyautogui.hotkey("alt", "left")

                open_hand_seen = False

    cv2.imshow("WORKING VERSION", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
