"""Tests für tools/pruefcode_lauf.py, mit kleinen Artefakten in einem temporären Ordner."""
import time

from tools import pruefcode_lauf as pl


def artefakt(wurzel, name, pruefung=None):
    ordner = wurzel / "artefakte" / "modul" / name
    ordner.mkdir(parents=True)
    (ordner / "artefakt.json").write_text("{}", encoding="utf-8")
    if pruefung is not None:
        (ordner / "pruefung.py").write_text(pruefung, encoding="utf-8")
    return ordner


def test_ok_und_ohne_pruefcode(tmp_path, capsys):
    artefakt(tmp_path, "gut", "print('ok     alles')\n")
    artefakt(tmp_path, "leer")
    assert pl.lauf(tmp_path) == 0
    aus = capsys.readouterr().out
    assert "ok     modul/gut" in aus
    assert "OHNE   modul/leer: kein Prüfcode" in aus
    assert "2 Artefakte: 1 ok, 0 Fehler, 1 ohne Prüfcode" in aus


def test_fehler_wird_gemeldet_und_lauf_geht_weiter(tmp_path, capsys):
    artefakt(tmp_path, "a-rot", "import sys\nprint('ok     eins')\nprint('FEHLER zwei')\nsys.exit(1)\n")
    artefakt(tmp_path, "b-absturz", "raise RuntimeError('kaputt')\n")
    artefakt(tmp_path, "c-gut", "pass\n")
    assert pl.lauf(tmp_path) == 1
    aus = capsys.readouterr().out
    assert "FEHLER modul/a-rot" in aus and "FEHLER zwei" in aus and "ok     eins" not in aus
    assert "RuntimeError: kaputt" in aus
    assert "ok     modul/c-gut" in aus
    assert "3 Artefakte: 1 ok, 2 Fehler, 0 ohne Prüfcode" in aus


def test_zeitlimit_beendet_auch_unterprozesse(tmp_path, capsys):
    artefakt(tmp_path, "haengt", "import subprocess, sys\n"
                                 "subprocess.run([sys.executable, '-c', 'import time; time.sleep(60)'])\n")
    start = time.monotonic()
    assert pl.lauf(tmp_path, zeitlimit=1) == 1
    assert time.monotonic() - start < 20
    assert "Zeitlimit 1 s überschritten" in capsys.readouterr().out


def test_keine_artefakte(tmp_path):
    assert pl.main(["--wurzel", str(tmp_path)]) == 2
