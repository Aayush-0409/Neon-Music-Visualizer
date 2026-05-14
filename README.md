# 🎵 Neon Music Visualizer

A real-time, gesture-controlled neon music visualizer built with Python, OpenCV, and MediaPipe. Control stunning neon light effects with just your hands — no keyboard needed.

---

## ✨ Features

- **4 Visual Modes** — BARS, CIRCLE, WAVE, and TUNNEL, each with a unique neon aesthetic
- **Hand Gesture Controls** — Switch modes, change colors, and control energy intensity using your webcam
- **Neon Glow Effect** — Multi-pass Gaussian blur bloom rendering for a realistic neon light look
- **Particle Burst System** — Pinch to trigger an explosion of neon particles
- **Live HUD Overlay** — On-screen display showing the active mode, energy bar, and current color

---

## 🖐️ Gesture Controls

| Gesture | Action |
|---|---|
| **Open Palm** | Increases visual energy / intensity |
| **Closed Hand** | Decreases visual energy |
| **Pinch** (thumb + index finger) | Cycles through neon colors + spawns particles |
| **Swipe Right** | Goes to the next visual mode |
| **Swipe Left** | Goes to the previous visual mode |

---

## 🎨 Visual Modes

| Mode | Description |
|---|---|
| `BARS` | Frequency-style vertical bars that pulse with energy |
| `CIRCLE` | Orbiting dots that expand and contract in a radial pattern |
| `WAVE` | A sine wave that ripples across the screen |
| `TUNNEL` | Concentric circles creating a deep neon tunnel effect |

---

## 🛠️ Tech Stack

- **Python 3.x**
- **OpenCV** (`cv2`) — rendering, glow effects, and camera capture
- **MediaPipe** — real-time hand landmark detection
- **NumPy** — array and image manipulation

---

## 📦 Installation

**1. Clone the repository**

```bash
git clone https://github.com/Aayush-0409/Neon-Music-Visualizer.git
cd Neon-Music-Visualizer
```

**2. Install dependencies**

```bash
pip install opencv-python numpy mediapipe
```

**3. Download the MediaPipe hand landmark model**

The `music.task` file (MediaPipe hand landmarker model) must be present in the project root. Download it from the [MediaPipe Models page](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) and place it in the same folder as `music.py`.

---

## ▶️ Usage

```bash
python music.py
```

Make sure your webcam is connected. The visualizer window will open automatically. Press **`Q`** to quit.

---

## 📁 Project Structure

```
Neon-Music-Visualizer/
│
├── music.py        # Main visualizer script
├── music.task      # MediaPipe hand landmarker model file
└── README.md
```

---

## ⚙️ How It Works

1. The webcam feed is captured and flipped horizontally for a mirror effect.
2. Each frame is passed to the MediaPipe Hand Landmarker running in `VIDEO` mode for low-latency landmark detection.
3. Gesture logic (open palm, pinch, swipe) is derived from the relative positions of hand landmarks.
4. Visual effects are drawn onto a black canvas using OpenCV drawing primitives.
5. A multi-pass Gaussian blur (3 kernel sizes) is additively blended onto the canvas to simulate neon bloom lighting.
6. The final neon canvas is composited over a darkened camera feed for a futuristic AR look.
7. A HUD is rendered on top showing the current mode, energy level, and active color.

---

## 🤝 Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request for bug fixes, new visual modes, or additional gesture controls.

---

## 📄 License

This project is open source. See the repository for details.
