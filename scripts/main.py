from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from opencloak.mask import HsvRange, compute_wait_ms

DEFAULT_RED_CLOAK = HsvRange(h_min=170, s_min=120, v_min=70, h_max=10, s_max=255, v_max=255)


def build_mask(hsv_frame, hsv_range: HsvRange, kernel, feather_ksize: int, cv2, np):
    """Build a morphologically refined, feathered alpha mask for the cloak region."""
    mask = np.zeros(hsv_frame.shape[:2], dtype=np.uint8)
    for lower, upper in hsv_range.subranges():
        sub = cv2.inRange(hsv_frame, np.array(lower, dtype=np.uint8), np.array(upper, dtype=np.uint8))
        mask = cv2.bitwise_or(mask, sub)

    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    mask = cv2.dilate(mask, kernel, iterations=1)

    if feather_ksize >= 3 and feather_ksize % 2 == 1:
        mask = cv2.GaussianBlur(mask, (feather_ksize, feather_ksize), 0)
    return mask


def composite_frame(background, frame, mask, np):
    """Blend background and live frame smoothly using float32 alpha compositing."""
    alpha = (mask.astype(np.float32) / 255.0)[..., np.newaxis]
    blended = background.astype(np.float32) * alpha + frame.astype(np.float32) * (1.0 - alpha)
    return np.clip(blended, 0, 255).astype(np.uint8)


def capture_background(cam, wait_ms: int, cv2):
    """Show live preview until the user presses 's' to lock the background frame."""
    while True:
        ret, frame = cam.read()
        if not ret:
            continue
        frame = cv2.flip(frame, 1)
        cv2.putText(
            frame,
            "Press 's' to capture background ('q' to quit)",
            (16, 32),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )
        cv2.imshow("OpenCloak", frame)
        key = cv2.waitKey(wait_ms) & 0xFF
        if key == ord("s"):
            return frame.copy()
        if key == ord("q"):
            return None


def run(camera_index: int, fps: int, feather: int) -> int:
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        print(f"Missing OpenCV/NumPy dependency: {exc}. Install with: uv sync --extra cv", file=sys.stderr)
        return 1

    wait_ms = compute_wait_ms(fps)
    kernel = np.ones((3, 3), np.uint8)

    cam = cv2.VideoCapture(camera_index)
    if not cam.isOpened():
        print(f"Failed to open camera index {camera_index}", file=sys.stderr)
        return 1

    try:
        background = capture_background(cam, wait_ms, cv2)
        if background is None:
            return 0

        cv2.namedWindow("Options")
        cv2.resizeWindow("Options", 560, 280)
        cv2.createTrackbar("Hue Min", "Options", DEFAULT_RED_CLOAK.h_min, 179, lambda _v: None)
        cv2.createTrackbar("Hue Max", "Options", DEFAULT_RED_CLOAK.h_max, 179, lambda _v: None)
        cv2.createTrackbar("Sat Min", "Options", DEFAULT_RED_CLOAK.s_min, 255, lambda _v: None)
        cv2.createTrackbar("Sat Max", "Options", DEFAULT_RED_CLOAK.s_max, 255, lambda _v: None)
        cv2.createTrackbar("Val Min", "Options", DEFAULT_RED_CLOAK.v_min, 255, lambda _v: None)
        cv2.createTrackbar("Val Max", "Options", DEFAULT_RED_CLOAK.v_max, 255, lambda _v: None)

        while True:
            ret, frame = cam.read()
            if not ret:
                continue
            frame = cv2.flip(frame, 1)
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

            hsv_range = HsvRange(
                h_min=cv2.getTrackbarPos("Hue Min", "Options"),
                h_max=cv2.getTrackbarPos("Hue Max", "Options"),
                s_min=cv2.getTrackbarPos("Sat Min", "Options"),
                s_max=max(
                    cv2.getTrackbarPos("Sat Min", "Options"),
                    cv2.getTrackbarPos("Sat Max", "Options"),
                ),
                v_min=cv2.getTrackbarPos("Val Min", "Options"),
                v_max=max(
                    cv2.getTrackbarPos("Val Min", "Options"),
                    cv2.getTrackbarPos("Val Max", "Options"),
                ),
            )

            mask = build_mask(hsv, hsv_range, kernel, feather, cv2, np)
            result = composite_frame(background, frame, mask, np)
            cv2.imshow("OpenCloak", result)

            key = cv2.waitKey(wait_ms) & 0xFF
            if key == ord("b"):
                background = frame.copy()
            elif key == ord("q"):
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Real-time HSV invisibility cloak compositor.")
    parser.add_argument("--camera", type=int, default=0, help="Camera device index (default: 0)")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS cap (default: 30)")
    parser.add_argument("--feather", type=int, default=11, help="Odd Gaussian feather kernel size (default: 11)")
    args = parser.parse_args()
    return run(args.camera, args.fps, args.feather)


if __name__ == "__main__":
    raise SystemExit(main())
