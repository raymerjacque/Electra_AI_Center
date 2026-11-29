---
name: opencv-mediapipe-integration
description: Sets up and utilizes OpenCV and MediaPipe within a Python virtual environment for computer vision tasks like image processing, color conversion, and hand landmarking foundations.
triggers: ["opencv", "mediapipe", "computer vision", "python opencv setup", "mediapipe image processing"]
---

# OpenCV & MediaPipe Integration

## Overview
This skill provides the verified procedure for setting up OpenCV and MediaPipe in a Python virtual environment, handling image manipulation via OpenCV, and integrating MediaPipe's image formats and tasks (such as color conversion and pipeline processing).

## Proven Procedure
1. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv /home/guy/venv/opencv_mediapipe
   source /home/guy/venv/opencv_mediapipe/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install opencv-python mediapipe numpy
   ```
3. Use OpenCV for image processing, camera capture, or drawing:
   ```python
   import cv2
   import numpy as np

   # Create a test image
   img = np.zeros((300, 300, 3], dtype=np.uint8)
   cv2.putText(img, "OpenCV Ready", (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
   cv2.imwrite('/tmp/opencv_test.png', img)
   ```
4. Use MediaPipe for image container management and color conversions:
   ```python
   import mediapipe as mp
   import cv2

   # Convert BGR to RGB for MediaPipe
   image = cv2.imread('/tmp/opencv_test.png')
   image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
   mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
   ```

## Pitfalls & Troubleshooting
- **Missing Model Files**: MediaPipe solutions like HandLandmarker or ObjectDetector require downloading specific `.tflite` model asset files into the working directory or specifying their absolute path.
- **Headless Environments**: Running OpenCV `cv2.imshow()` in a headless container or SSH session will fail. Use `cv2.imwrite()` to save outputs for inspection.
