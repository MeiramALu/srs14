"""Сбор датасета с веб-камеры. Рамка руки строится автоматически (MediaPipe) и сохраняется в формате YOLO.

Управление: клавиши 1-7 выбирают букву (М Е Й Р А Б К), ПРОБЕЛ — старт/стоп записи, Q — выход.
Советы: меняйте угол, расстояние, фон и освещение; ~150-300 кадров на букву.
"""
import sys, time
import cv2
import mediapipe as mp
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from config import CLASSES, DATA, TRANSLIT

SRC = sys.argv[1] if len(sys.argv) > 1 else 0
PAD, EVERY = 0.15, 0.12  # отступ рамки, пауза между кадрами (сек)


def put_text(img, text, xy, size=28, color=(0, 255, 0)):
    """cv2 не умеет кириллицу — рисуем через PIL."""
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)
    ImageDraw.Draw(pil).text(xy, text, font=font, fill=color[::-1])
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def hand_box(lm, w, h):
    xs = [p.x for p in lm.landmark]; ys = [p.y for p in lm.landmark]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    bw, bh = x1 - x0, y1 - y0
    x0, x1 = max(0, x0 - bw * PAD), min(1, x1 + bw * PAD)
    y0, y1 = max(0, y0 - bh * PAD), min(1, y1 + bh * PAD)
    return x0, y0, x1, y1


def open_cam(src):
    """src: номер камеры (0,1..) или URL потока с телефона, напр. http://192.168.0.5:8080/video"""
    if str(src) == "okam":
        from window_cam import WindowCam
        return WindowCam()
    return cv2.VideoCapture(int(src), cv2.CAP_DSHOW) if str(src).isdigit() else cv2.VideoCapture(src)


def main():
    (DATA / "raw" / "images").mkdir(parents=True, exist_ok=True)
    (DATA / "raw" / "labels").mkdir(parents=True, exist_ok=True)
    cap = open_cam(sys.argv[1] if len(sys.argv) > 1 else 0)
    hands = mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.6)
    cls, rec, last, shown = 0, False, 0, False
    counts = {c: len(list((DATA / "raw" / "images").glob(f"{TRANSLIT[c]}_*.jpg"))) for c in CLASSES}
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if str(SRC) != "okam":
            frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]
        res = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        view = frame.copy()
        if res.multi_hand_landmarks:
            x0, y0, x1, y1 = hand_box(res.multi_hand_landmarks[0], w, h)
            cv2.rectangle(view, (int(x0 * w), int(y0 * h)), (int(x1 * w), int(y1 * h)), (0, 255, 0), 2)
            if rec and time.time() - last > EVERY:
                last = time.time()
                name = f"{TRANSLIT[CLASSES[cls]]}_{counts[CLASSES[cls]]:05d}"
                cv2.imwrite(str(DATA / "raw" / "images" / f"{name}.jpg"), frame)
                (DATA / "raw" / "labels" / f"{name}.txt").write_text(
                    f"{cls} {(x0+x1)/2:.6f} {(y0+y1)/2:.6f} {x1-x0:.6f} {y1-y0:.6f}\n")
                counts[CLASSES[cls]] += 1
        status = f"Буква: {CLASSES[cls]}  кадров: {counts[CLASSES[cls]]}  {'ЗАПИСЬ' if rec else 'пауза'}"
        view = put_text(view, status, (10, 10), color=(0, 0, 255) if rec else (0, 255, 0))
        view = put_text(view, "1-7 буква | ПРОБЕЛ запись | Q выход", (10, h - 40), 22, (255, 255, 255))
        cv2.imshow("collect", view)
        if not shown:
            cv2.namedWindow("collect", cv2.WINDOW_NORMAL); cv2.resizeWindow("collect", 960, 540); cv2.moveWindow("collect", 20, 20); shown = True
        k = cv2.waitKey(1) & 0xFF
        if k == ord("q"): break
        if k == ord(" "): rec = not rec
        if ord("1") <= k < ord("1") + len(CLASSES): cls, rec = k - ord("1"), False
    cap.release(); cv2.destroyAllWindows()
    print(counts)


if __name__ == "__main__":
    main()
