"""Real-time распознавание жестов YOLOv5 с камеры и сборка имени. Q — выход, R — сброс."""
import sys, cv2, torch, numpy as np
from PIL import Image, ImageDraw, ImageFont
from config import ROOT, NAME
from name_builder import NameBuilder

CONF = 0.5


def put_text(img, text, xy, size=32, color=(0, 255, 0)):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    ImageDraw.Draw(pil).text(xy, text, font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size), fill=color[::-1])
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def main(weights=str(ROOT / "best.pt"), cam="0"):
    model = torch.hub.load(str(ROOT / "yolov5"), "custom", path=weights, source="local")
    model.conf = CONF
    if str(cam) == "okam":
        from window_cam import WindowCam
        cap = WindowCam()
    else:
        cap = cv2.VideoCapture(int(cam), cv2.CAP_DSHOW) if str(cam).isdigit() else cv2.VideoCapture(cam)
    nb = NameBuilder()
    cv2.namedWindow("kz-sign", cv2.WINDOW_NORMAL); cv2.resizeWindow("kz-sign", 960, 540); cv2.moveWindow("kz-sign", 20, 20)
    while True:
        ok, frame = cap.read()
        if not ok: break
        frame = frame if str(cam) == "okam" else cv2.flip(frame, 1)
        det = model(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), size=640).xyxy[0].cpu().numpy()
        letter = None
        if len(det):
            x0, y0, x1, y1, conf, c = max(det, key=lambda d: d[4])
            letter = model.names[int(c)]
            cv2.rectangle(frame, (int(x0), int(y0)), (int(x1), int(y1)), (0, 255, 0), 2)
            frame = put_text(frame, f"{letter} {conf:.2f}", (int(x0), max(0, int(y0) - 36)), 28)
        nb.update(letter)
        frame = put_text(frame, f"Имя: {nb.text}" + (" ✔" if nb.done else ""), (10, 10), 40, (0, 0, 255) if nb.done else (255, 255, 0))
        cv2.imshow("kz-sign", frame)
        k = cv2.waitKey(1) & 0xFF
        if k == ord("q"): break
        if k == ord("r"): nb.reset()
    cap.release(); cv2.destroyAllWindows()


if __name__ == "__main__":
    main(*sys.argv[1:3])
