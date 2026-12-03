"""Обучение YOLOv5s на датасете жестов, затем оценка на test-выборке."""
import subprocess, sys, shutil
from config import ROOT, DATA

py, y5 = sys.executable, ROOT / "yolov5"
epochs = sys.argv[1] if len(sys.argv) > 1 else "100"
subprocess.run([py, "train.py", "--img", "640", "--batch", "16", "--epochs", epochs, "--data", str(DATA / "data.yaml"),
                "--weights", "yolov5s.pt", "--project", str(ROOT / "runs"), "--name", "gestures", "--exist-ok", "--workers", "2"],
               cwd=y5, check=True)
best = ROOT / "runs" / "gestures" / "weights" / "best.pt"
shutil.copy(best, ROOT / "best.pt")
subprocess.run([py, "val.py", "--weights", str(best), "--data", str(DATA / "data.yaml"), "--task", "test",
                "--project", str(ROOT / "runs"), "--name", "test", "--exist-ok"], cwd=y5, check=True)
