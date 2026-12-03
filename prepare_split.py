"""Делит dataset/raw на train/val/test (70/20/10) и пишет data.yaml для YOLOv5."""
import random, shutil
from config import DATA, CLASSES

random.seed(0)
imgs = sorted((DATA / "raw" / "images").glob("*.jpg"))
assert imgs, "Нет данных: сначала запустите collect_dataset.py"
# делим блоками по классу и по порядку записи, чтобы соседние почти одинаковые кадры не утекали между выборками
by_cls = {}
for p in imgs:
    by_cls.setdefault(p.name.split("_")[0], []).append(p)
for s in ("train", "val", "test"):
    shutil.rmtree(DATA / s, ignore_errors=True)
    (DATA / s / "images").mkdir(parents=True); (DATA / s / "labels").mkdir(parents=True)
for files in by_cls.values():
    n = len(files); a, b = int(n * .7), int(n * .9)
    parts = {"train": files[:a], "val": files[a:b], "test": files[b:]}
    for s, fl in parts.items():
        for p in fl:
            shutil.copy(p, DATA / s / "images" / p.name)
            shutil.copy(DATA / "raw" / "labels" / (p.stem + ".txt"), DATA / s / "labels" / (p.stem + ".txt"))
yaml = f"path: {DATA.as_posix()}\ntrain: train/images\nval: val/images\ntest: test/images\nnc: {len(CLASSES)}\nnames: {CLASSES}\n"
(DATA / "data.yaml").write_text(yaml, encoding="utf-8")
print({s: len(list((DATA / s / "images").glob('*.jpg'))) for s in ("train", "val", "test")})
