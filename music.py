import cv2
import numpy as np
import math
import time
import random
import mediapipe as mp
from mediapipe.tasks import python as mp_python

# ---------------- CAMERA ----------------
cap = cv2.VideoCapture(0)

# ---------------- MEDIAPIPE ----------------
BaseOptions = mp_python.BaseOptions
HandLandmarker = mp_python.vision.HandLandmarker
HandLandmarkerOptions = mp_python.vision.HandLandmarkerOptions
RunningMode = mp_python.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="music.task"),
    running_mode=RunningMode.VIDEO,
    num_hands=1
)
landmarker = HandLandmarker.create_from_options(options)

# ---------------- SETTINGS ----------------
modes = ["BARS", "CIRCLE", "WAVE", "TUNNEL"]
mode_index = 0
mode_anim = 0

neon_colors = [
    (255, 0, 255),
    (0, 255, 255),
    (255, 255, 0),
    (0, 255, 0),
    (255, 0, 0)
]
color_index = 0

energy = 0.4
phase = 0
last_pinch = 0
last_swipe = 0
prev_x = None

particles = []

# ---------------- HELPERS ----------------
def open_palm(hand):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    return all(hand[t].y < hand[p].y for t, p in zip(tips, pips))

def pinch(hand):
    t = hand[4]
    i = hand[8]
    return math.hypot(t.x - i.x, t.y - i.y) < 0.04

def spawn_particles(x, y, color):
    for _ in range(30):
        particles.append({
            "x": x,
            "y": y,
            "vx": random.uniform(-4, 4),
            "vy": random.uniform(-4, 4),
            "life": random.randint(20, 40),
            "size": random.randint(3, 6),
            "color": color
        })

# ---------------- MAIN LOOP ----------------
timestamp = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    canvas = np.zeros_like(frame)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = landmarker.detect_for_video(mp_image, timestamp)
    timestamp += 1

    if result.hand_landmarks:
        hand = result.hand_landmarks[0]
        x = int(hand[8].x * w)
        y = int(hand[8].y * h)

        if open_palm(hand):
            energy = min(1.0, energy + 0.02)
        else:
            energy = max(0.3, energy - 0.01)

        if pinch(hand) and time.time() - last_pinch > 0.5:
            color_index = (color_index + 1) % len(neon_colors)
            spawn_particles(x, y, neon_colors[color_index])
            last_pinch = time.time()

        if prev_x:
            dx = x - prev_x
            if abs(dx) > 120 and time.time() - last_swipe > 0.6:
                mode_index = (mode_index + (1 if dx > 0 else -1)) % len(modes)
                mode_anim = 30
                last_swipe = time.time()
        prev_x = x

        phase += (x - w // 2) * 0.0003
    else:
        prev_x = None

    color = neon_colors[color_index]

    # ---------------- VISUAL MODES ----------------
    if modes[mode_index] == "TUNNEL":
        for i in range(40):
            depth = i / 40
            r = int((1 - depth) * energy * 400)
            thickness = int(6 * (1 - depth))
            if r > 0 and thickness > 0:
                cv2.circle(canvas, (w//2, h//2), r, color, thickness, cv2.LINE_AA)

    elif modes[mode_index] == "BARS":
        for i in range(60):
            depth = i / 60
            x = int(i * w / 60)
            y = int((math.sin(i*0.4 + phase)+1) * energy * h * 0.4)
            thickness = int(2 + 6*(1-depth))
            if thickness > 0:
                cv2.line(canvas, (x, h//2-y), (x, h//2+y), color, thickness, cv2.LINE_AA)

    elif modes[mode_index] == "CIRCLE":
        for i in range(80):
            angle = i * 2 * math.pi / 80
            r = int((math.sin(phase+i*0.3)+1) * energy * 250)
            cx = int(w//2 + r * math.cos(angle))
            cy = int(h//2 + r * math.sin(angle))
            cv2.circle(canvas, (cx, cy), 5, color, -1, cv2.LINE_AA)

    elif modes[mode_index] == "WAVE":
        for x in range(0, w, 6):
            y = int(h//2 + math.sin(x*0.02 + phase) * energy * 250)
            cv2.circle(canvas, (x, y), 5, color, -1, cv2.LINE_AA)

    # ---------------- PARTICLES ----------------
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1
        if p["life"] <= 0:
            particles.remove(p)
            continue
        cv2.circle(canvas, (int(p["x"]), int(p["y"])),
                   p["size"], p["color"], -1, cv2.LINE_AA)

    # ---------------- ADVANCED NEON GLOW ----------------
    # Darken background camera feed to make neon more prominent
    dark_frame = cv2.addWeighted(frame, 0.35, np.zeros_like(frame), 0, 0)
    
    # Multi-pass Gaussian blur for a realistic light bloom (bloom effect)
    blur1 = cv2.GaussianBlur(canvas, (9, 9), 0)
    blur2 = cv2.GaussianBlur(canvas, (21, 21), 0)
    blur3 = cv2.GaussianBlur(canvas, (45, 45), 0)
    
    # Additive blend of the blurs
    glow = cv2.add(blur1, blur2)
    glow = cv2.add(glow, blur3)
    
    # Add the crisp original canvas to the glow to form the neon core
    final_neon = cv2.add(glow, canvas)
    
    # Additive blend the neon effect over the darkened camera feed
    frame = cv2.add(dark_frame, final_neon)

    # ---------------- HUD UI ----------------
    ui_overlay = frame.copy()
    
    # Draw top bar
    cv2.rectangle(ui_overlay, (0, 0), (w, 60), (15, 15, 15), -1)
    
    # Mode indicator
    cv2.putText(ui_overlay, f"[{modes[mode_index]}]", (20, 40), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
    
    # Energy Bar
    energy_label_x = w // 2 - 140
    cv2.putText(ui_overlay, "ENERGY", (energy_label_x, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    bar_x = energy_label_x + 90
    bar_width = 150
    bar_fill = int((energy - 0.3) / 0.7 * bar_width)  # Energy ranges from 0.3 to 1.0
    bar_fill = max(0, min(bar_width, bar_fill))
    cv2.rectangle(ui_overlay, (bar_x, 25), (bar_x + bar_width, 45), (50, 50, 50), -1)
    cv2.rectangle(ui_overlay, (bar_x, 25), (bar_x + bar_width, 45), (200, 200, 200), 1)
    cv2.rectangle(ui_overlay, (bar_x, 25), (bar_x + bar_fill, 45), color, -1)
    
    # Color indicator
    color_label_x = w - 160
    cv2.putText(ui_overlay, "COLOR:", (color_label_x, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    cv2.circle(ui_overlay, (color_label_x + 90, 35), 12, color, -1)
    cv2.circle(ui_overlay, (color_label_x + 90, 35), 14, (255, 255, 255), 1)
    
    # Blend UI overlay
    frame = cv2.addWeighted(ui_overlay, 0.85, frame, 0.15, 0)

    # ---------------- MODE ANIMATION ----------------
    if mode_anim > 0:
        alpha = mode_anim / 30.0
        anim_overlay = frame.copy()
        text_size = cv2.getTextSize(modes[mode_index], cv2.FONT_HERSHEY_DUPLEX, 2.0, 4)[0]
        text_x = w // 2 - text_size[0] // 2
        text_y = h // 2 + text_size[1] // 2
        cv2.putText(anim_overlay, modes[mode_index], (text_x, text_y), cv2.FONT_HERSHEY_DUPLEX, 2.0, color, 4)
        frame = cv2.addWeighted(anim_overlay, alpha, frame, 1 - alpha, 0)
        mode_anim -= 1

    cv2.imshow("Neon Visualizer PRO MAX", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
