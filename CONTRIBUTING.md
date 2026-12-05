# Contributing to N-LINK

Thank you for your interest in improving N-LINK! This document provides guidelines for contributing.

## Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Test locally (see below)
5. Submit a pull request
## Development Setup

### Host Software (Python)

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

pip install -r host/requirements.txt
python host/sonic.py
```
## Firmware (Arduino)

1. Install Arduino IDE
2. Install libraries: `Servo`, `Wire`, `Adafruit BMP280`
3. Open `firmware/Flight_Control/Flight_Control.ino`
4. Upload to Arduino Nano
   ---

## Code Style

### Python (`host/`)

- Use `black` for formatting: `black host/sonic.py`
- Use `ruff` for linting: `ruff check host/`
- Type hints for public functions
- No Windows-specific imports (`winsound`, etc.)
- English comments only

### C++ (`firmware/`)

- Follow Arduino coding conventions
- No blocking calls in `loop()` (use `millis()`)
- Always include failsafe logic
- English comments only
  ---

## Testing

### Host Software

```bash
# Manual testing
python host/sonic.py

# Verify camera detection
python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"
```

### Firmware

- Test servo response with Serial Monitor
- Verify BMP280 readings: `Serial.println(bmp.readAltitude(1013.25))`
- Test failsafe: disconnect Serial, verify servos return to 90°

---

## Pull Request Guidelines

- One feature/fix per PR
- Include description of changes
- Reference issues if applicable
- Ensure code compiles/runs without errors
- Update documentation if needed

---

## Safety Requirements

Any changes to firmware must:

- Maintain failsafe behavior (servos neutral on signal loss)
- Preserve hold-to-launch mechanism (2-second button hold)
- Keep parachute deployment logic intact
- Not remove safety interlocks

---

## Questions?

Open an issue with the label `question` or contact the maintainer.

---

## `host/requirements.txt`

```txt
opencv-python>=4.8.0
ultralytics>=8.0.0
pyserial>=3.5
numpy>=1.24.0
```
