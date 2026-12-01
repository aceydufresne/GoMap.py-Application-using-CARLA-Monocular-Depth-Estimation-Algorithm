import cv2 as cv
import time
import numpy as np

cv.setUseOptimized(True)
cv.setNumThreads(1)


def warmup():
    dummy = np.random.randint(0, 256, (512, 512, 3), dtype=np.uint8)

    for _ in range(10):
        resized = cv.resize(dummy, (512, 512))
        gray = cv.cvtColor(resized, cv.COLOR_BGR2GRAY)
        kp, desc = orb.detectAndCompute(gray, None)
        if desc is not None and len(desc) >= 2:
            flann.knnMatch(desc, desc, k=2)

    print("OpenCV warm-up complete.")


orb = cv.ORB_create(nfeatures=500, nlevels=1, fastThreshold=20, scoreType=cv.ORB_FAST_SCORE)
indexParams = dict(algorithm=6, table_number=6, key_size=12, multi_probe_level=1)
flann = cv.FlannBasedMatcher(indexParams, {})


def orbFeatures(img):
    start = time.perf_counter()
    img = cv.resize(img, (512, 512))
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    keypoints, descriptors = orb.detectAndCompute(gray, None)
    elapsed = (time.perf_counter() - start) * 1000
    print(f"ORB extraction: {elapsed:.3f} ms")

    return img, keypoints, descriptors


def flannMatch(desc1, desc2, ratio=0.85):
    if desc1 is None or desc2 is None or len(desc2) < 2:
        return []

    start = time.perf_counter()

    matches = flann.knnMatch(desc1, desc2, k=2)
    goodMatches = []
    for pair in matches:
        if len(pair) == 2:
            m, n = pair

            if m.distance < ratio * n.distance:
                goodMatches.append(m)

    elapsed = (time.perf_counter() - start) * 1000
    print(f"FLANN matching: {elapsed:.3f} ms")
    print(f"Good matches: {len(goodMatches)}")
    print(f"Match ratio: {len(goodMatches) / len(desc1) * 100:.2f}%")

    return goodMatches


def floodMask(img, keypoints, matches, tolerance=20):
    start = time.perf_counter()

    h, w = img.shape[:2]

    mask = np.zeros((h + 2, w + 2), dtype=np.uint8)

    blur = cv.GaussianBlur(img, (3, 3), 0)

    flags = (
        4
        | cv.FLOODFILL_MASK_ONLY
        | cv.FLOODFILL_FIXED_RANGE
        | (255 << 8)
    )

    for match in matches:
        x, y = keypoints[match.queryIdx].pt
        x, y = int(x), int(y)

        if mask[y + 1, x + 1] != 0:
            continue

        cv.floodFill(
            blur,
            mask,
            (x, y),
            (0, 0, 0),
            loDiff=(tolerance,) * 3,
            upDiff=(tolerance,) * 3,
            flags=flags
        )

    mask = mask[1:-1, 1:-1].copy()

    kernel = np.ones((5, 5), np.uint8)

    mask = cv.morphologyEx(
        mask, cv.MORPH_CLOSE, kernel
    )

    elapsed = (time.perf_counter() - start) * 1000

    print(f"Flood masking: {elapsed:.3f} ms")

    return mask


if __name__ == "__main__":
    img1 = cv.imread(r"c:\Users\Acey\Downloads\webcam2.jpg")
    img2 = cv.imread(r"F:\CARLA\renders\vggheads\00e532efef529d2bdd6695bd\003.png")

    if img1 is not None and img2 is not None:

        start = time.perf_counter()
        warmup()
        start = time.perf_counter()

        img1, kp1, desc1 = orbFeatures(img1)
        img2, kp2, desc2 = orbFeatures(img2)

        matches = flannMatch(desc1, desc2)
        mask = floodMask(img1, kp1, matches, tolerance=20)

        maskedImage = cv.bitwise_and(img1, img1, mask=mask)

        cv.imshow("Flood Mask", maskedImage)
        cv.imshow("Masked Image", maskedImage)
        elapsed = (time.perf_counter() - start) * 1000
        print(f"Total processing: {elapsed:.3f} ms")

        output = cv.drawMatches(img1, kp1, img2, kp2, matches, None, flags=cv.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
        cv.imshow("FLANN Matches", output)
        cv.waitKey(0)
        cv.destroyAllWindows()

    else:
        print("Error loading images")
