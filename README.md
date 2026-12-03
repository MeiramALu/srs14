# SRS14 — распознавание казахского дактиля (YOLOv5) → имя МЕЙРАМБЕК

Камера в реальном времени → YOLOv5 находит руку и класс буквы → буквы собираются в имя.
Классы (7): М, Е, Й, Р, А, Б, К.

Подробно, как всё работает: [ARCHITECTURE.md](ARCHITECTURE.md)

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
- `window_cam.py` — «камера» из окна O-KAM Pro (камера по сети): `collect_dataset.py okam`, `realtime.py best.pt okam`.
  Окно O-KAM можно перекрывать, но нельзя сворачивать. Любая другая камера: номер (`0`) или URL потока.
- MediaPipe не работает с кириллицей в пути — запускайте через ASCII-путь (ссылка/junction) или клонируйте в папку с латинским именем.

## Датасет
1583 кадра (М 151, Е 157, Й 258, Р 223, А 252, Б 266, К 276), рамки авто (MediaPipe); `dataset/raw`, сплит 1105/316/162.

## Результаты (YOLOv5s, 80 эпох, RTX 4060 Ti, test = 162 кадра)
| Класс | P | R | mAP50 |
|---|---|---|---|
| все | 0.991 | 1.000 | 0.995 |
| Й | 0.992 | 1.000 | 0.995 |

Графики и confusion matrix — в `results/`. Оговорка: все кадры сняты одним человеком, на одной камере и в одной комнате, поэтому на другом фоне/человеке точность будет ниже.
Модель: `best.pt`.
