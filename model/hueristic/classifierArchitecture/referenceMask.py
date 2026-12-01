import numpy as np
import time
from pathlib import Path
import cv2 as cv

cv.setUseOptimized(True)
cv.setNumThreads(1)

modelPath = Path(
    r"F:\CARLA\v2\face_detection_yunet_2023mar.onnx"
)

inputPath = Path(
    r"C:\Users\Acey\Downloads\testingCompare.jpg"
)

if not modelPath.is_file():
    raise FileNotFoundError(modelPath)

# Load input image
img = cv.imread(str(inputPath))

if img is None:
    raise ValueError("Failed to load input image")

img = cv.resize(img, (320, 320))

# Initialize YuNet
detector = cv.FaceDetectorYN.create(
    str(modelPath),
    "",
    (320, 320),
    0.8,
    0.3,
    5000
)

# Warm up the detector
for _ in range(5):
    detector.detect(img)

# Benchmark
times = []

for _ in range(100):

    start = time.perf_counter()

    _, faces = detector.detect(img)

    elapsed = (time.perf_counter() - start) * 1000
    times.append(elapsed)

print("\n--- YuNet Benchmark ---")
print(f"Average: {np.mean(times):.3f} ms")
print(f"Median:  {np.median(times):.3f} ms")
print(f"Minimum: {np.min(times):.3f} ms")
print(f"Maximum: {np.max(times):.3f} ms")
print(f"P95:     {np.percentile(times, 95):.3f} ms")
print(f"FPS:     {1000 / np.mean(times):.2f}")

# Visualize detected faces
preview = img.copy()

if faces is not None:

    print(f"Faces detected: {len(faces)}")

    for face in faces:

        x, y, w, h = face[:4].astype(int)
        confidence = face[-1]

        print(f"Confidence: {confidence:.4f}")

        # Bounding box
        cv.rectangle(
            preview,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

        # Facial landmarks
        landmarks = face[4:14].reshape(5, 2)

        for px, py in landmarks:

            cv.circle(
                preview,
                (int(px), int(py)),
                3,
                (0, 0, 255),
                -1
            )

        print("Facial landmarks:")
        print(landmarks)

else:
    print("No faces detected")

cv.imshow("Input", img)
cv.imshow("YuNet Detection", preview)

cv.waitKey(0)
cv.destroyAllWindows()
