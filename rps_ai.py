import cv2
import mediapipe as mp
import random
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

# Game variables
choices = ["rock", "paper", "scissors"]
user_score = 0
computer_score = 0

# Function to detect gesture
def detect_gesture(hand_landmarks):
    # Finger tip landmarks
    tips = [8, 12, 16, 20]
    fingers_up = []

    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers_up.append(1)
        else:
            fingers_up.append(0)

    # Rock: all fingers down
    if sum(fingers_up) == 0:
        return "rock"
    # Paper: all fingers up
    elif sum(fingers_up) == 4:
        return "paper"
    # Scissors: index + middle finger up
    elif fingers_up[0] == 1 and fingers_up[1] == 1 and fingers_up[2] == 0 and fingers_up[3] == 0:
        return "scissors"
    else:
        return None

# Open webcam
cap = cv2.VideoCapture(0)

start_time = time.time()
gesture = None

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            gesture = detect_gesture(hand_landmarks)

    # Play every 3 seconds
    if time.time() - start_time > 3 and gesture:
        computer_choice = random.choice(choices)
        print(f"You: {gesture} | Computer: {computer_choice}")

        if gesture == computer_choice:
            winner = "Draw"
        elif (gesture == "rock" and computer_choice == "scissors") or \
             (gesture == "paper" and computer_choice == "rock") or \
             (gesture == "scissors" and computer_choice == "paper"):
            winner = "You win!"
            user_score += 1
        else:
            winner = "Computer wins!"
            computer_score += 1

        print(f"Score - You: {user_score} | Computer: {computer_score}\n")
        start_time = time.time()

    cv2.putText(frame, f"Your Score: {user_score} | Computer: {computer_score}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("Rock-Paper-Scissors AI", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
