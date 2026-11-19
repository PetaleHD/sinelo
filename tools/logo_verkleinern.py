#!/usr/bin/env python3
"""Verkleinert die Logo-PNGs für das Web (nur Skalieren, keine Veränderung).

Reines Python ohne Pillow: PNG lesen, mit Flächenmittel (Box-Filter, bei
Transparenz mit vormultiplizierter Farbe) verkleinern, wieder als PNG schreiben.
Aufruf: python3 tools/logo_verkleinern.py <quellordner> <zielordner>
"""
import struct
import sys
import zlib
from pathlib import Path


def png_lesen(daten):
    """Gibt (breite, hoehe, kanaele, zeilen) zurück; nur 8 Bit, nicht interlaced."""
    assert daten[:8] == b"\x89PNG\r\n\x1a\n", "kein PNG"
    pos, idat = 8, b""
    while pos < len(daten):
        laenge, typ = struct.unpack(">I4s", daten[pos:pos + 8])
        block = daten[pos + 8:pos + 8 + laenge]
        pos += 12 + laenge
        if typ == b"IHDR":
            b, h, tiefe, farbtyp, _, _, interlace = struct.unpack(">IIBBBBB", block)
        elif typ == b"IDAT":
            idat += block
    assert tiefe == 8 and interlace == 0 and farbtyp in (2, 6), "nur RGB/RGBA, 8 Bit"
    k = 3 if farbtyp == 2 else 4
    roh = zlib.decompress(idat)
    zeile = b * k
    zeilen, vorher = [], bytearray(zeile)
    for y in range(h):
        filt = roh[y * (zeile + 1)]
        akt = bytearray(roh[y * (zeile + 1) + 1:(y + 1) * (zeile + 1)])
        for i in range(zeile):
            a = akt[i - k] if i >= k else 0
            b_ = vorher[i]
            c = vorher[i - k] if i >= k else 0
            if filt == 1:
                akt[i] = (akt[i] + a) & 255
            elif filt == 2:
                akt[i] = (akt[i] + b_) & 255
            elif filt == 3:
                akt[i] = (akt[i] + ((a + b_) >> 1)) & 255
            elif filt == 4:
                p = a + b_ - c
                pa, pb, pc = abs(p - a), abs(p - b_), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (b_ if pb <= pc else c)
                akt[i] = (akt[i] + pr) & 255
        zeilen.append(akt)
        vorher = akt
    return b, h, k, zeilen


def verkleinern(b, h, k, zeilen, neue_h):
    """Box-Filter mit ganzzahligem oder gebrochenem Faktor."""
    neue_b = round(b * neue_h / h)
    fx, fy = b / neue_b, h / neue_h
    aus = []
    for ny in range(neue_h):
        y0, y1 = ny * fy, (ny + 1) * fy
        zeile = bytearray()
        for nx in range(neue_b):
            x0, x1 = nx * fx, (nx + 1) * fx
            summe, gew = [0.0] * k, 0.0
            for y in range(int(y0), min(h, int(y1) + 1)):
                wy = min(y + 1, y1) - max(y, y0)
                if wy <= 0:
                    continue
                for x in range(int(x0), min(b, int(x1) + 1)):
                    wx = min(x + 1, x1) - max(x, x0)
                    if wx <= 0:
                        continue
                    w = wx * wy
                    px = zeilen[y][x * k:(x + 1) * k]
                    alpha = px[3] / 255 if k == 4 else 1.0
                    for c in range(3):
                        summe[c] += px[c] * alpha * w
                    if k == 4:
                        summe[3] += px[3] * w
                    gew += w
            if k == 4:
                a = summe[3] / gew
                alpha_sum = summe[3] / 255
                for c in range(3):
                    zeile.append(min(255, round(summe[c] / alpha_sum)) if alpha_sum > 0 else 0)
                zeile.append(round(a))
            else:
                for c in range(3):
                    zeile.append(round(summe[c] / gew))
        aus.append(zeile)
    return neue_b, neue_h, aus


def png_schreiben(pfad, b, h, k, zeilen):
    def block(typ, inhalt):
        return struct.pack(">I", len(inhalt)) + typ + inhalt + struct.pack(">I", zlib.crc32(typ + inhalt))
    roh = b"".join(b"\x00" + bytes(z) for z in zeilen)
    farbtyp = 6 if k == 4 else 2
    pfad.write_bytes(b"\x89PNG\r\n\x1a\n" + block(b"IHDR", struct.pack(">IIBBBBB", b, h, 8, farbtyp, 0, 0, 0))
                     + block(b"IDAT", zlib.compress(roh, 9)) + block(b"IEND", b""))


def main(quelle, ziel):
    quelle, ziel = Path(quelle), Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    # Kopfleiste: 36 px Höhe, doppelt für scharfe Anzeige
    for name, ausgabe, hoehe in (
        ("sinelo-logo-transparent.png", "sinelo-logo-kopf.png", 72),
        ("sinelo-logo-gruen.png", "sinelo-logo-gruen.png", 256),
    ):
        b, h, k, z = png_lesen((quelle / name).read_bytes())
        nb, nh, nz = verkleinern(b, h, k, z, hoehe)
        png_schreiben(ziel / ausgabe, nb, nh, k, nz)
        print(f"{ausgabe}: {nb}x{nh}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
