"""Общие настройки проекта: алфавит жестов и целевое имя."""
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "dataset"
NAME = "МЕЙРАМБЕК"
# Классы = уникальные буквы имени в порядке появления (id для YOLO = индекс)
CLASSES = list(dict.fromkeys(NAME))  # М Е Й Р А Б К
# латиница для имён файлов
TRANSLIT = {"М": "M", "Е": "E", "Й": "Y", "Р": "R", "А": "A", "Б": "B", "К": "K"}
