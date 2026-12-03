import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from name_builder import NameBuilder
from config import NAME, CLASSES


def feed(nb, seq, hold=3):
    for l in seq:
        for _ in range(hold):
            nb.update(l)
        nb.update(None)  # пауза между буквами


def test_full_name():
    nb = NameBuilder(hold=3)
    feed(nb, list(NAME))
    assert nb.done and nb.text == NAME


def test_ignores_wrong_and_short():
    nb = NameBuilder(hold=3)
    nb.update("К"); nb.update("К")          # слишком коротко
    assert nb.text == ""
    feed(nb, ["К"])                           # не та буква (ждём М)
    assert nb.text == ""
    feed(nb, ["М"])
    assert nb.text == "М"


def test_hold_does_not_repeat():
    nb = NameBuilder(hold=3)
    for _ in range(20):
        nb.update("М")
    assert nb.text == "М"


def test_classes():
    assert CLASSES == list("МЕЙРАБК")
