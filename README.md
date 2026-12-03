# SRS14 — распознавание казахского дактиля (YOLOv5) → имя МЕЙРАМБЕК

Камера в реальном времени → YOLOv5 находит руку и класс буквы → буквы собираются в имя.
Классы (7): М, Е, Й, Р, А, Б, К.

## Запуск (PowerShell)
```
uv venv --python 3.11
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
uv pip install -r requirements.txt -r yolov5\requirements.txt
.venv\Scripts\python collect_dataset.py     # 1) сбор датасета (1-7 буква, ПРОБЕЛ запись, Q выход)
.venv\Scripts\python prepare_split.py       # 2) train/val/test 70/20/10 + data.yaml
.venv\Scripts\python train.py 100           # 3) обучение + оценка на test -> best.pt
.venv\Scripts\python realtime.py            # 4) камера, вывод имени (R сброс, Q выход)
.venv\Scripts\python -m pytest tests        # тесты логики сборки имени
```
## Как устроено
- `collect_dataset.py` — рамки рук ставятся автоматически через MediaPipe Hands и пишутся в формате YOLO.
- `name_builder.py` — буква принимается после 8 кадров подряд; повтор буквы — после паузы/смены жеста.
- Конвейер обучения проверен на синтетических данных (3 эпохи на RTX 4060 Ti).
