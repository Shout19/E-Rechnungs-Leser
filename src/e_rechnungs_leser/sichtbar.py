"""Macht aus einer ZUGFeRD-Rechnung ein PDF ohne eingebettete Daten und liest dessen Textebene.

Der Leser bekommt nur dieses Ergebnis. So kann die XML nicht versehentlich in die Messung einfließen.
"""

import io
from itertools import pairwise

import pdfplumber
import pypdf
from pdfplumber.utils import cluster_objects

SPALTENLUECKE = 12  # Punkt, etwa vier Leerzeichen bei üblicher Schriftgröße


def ohne_anhaenge(pdf: bytes) -> bytes:
    schreiber = pypdf.PdfWriter()
    for seite in pypdf.PdfReader(io.BytesIO(pdf)).pages:
        # Nur die Seiten kommen mit. Anhänge, XMP-Daten und Dokumenttitel hängen am Katalog und bleiben zurück.
        for schluessel in ("/AF", "/Metadata", "/PieceInfo", "/Annots"):
            seite.pop(schluessel, None)
        schreiber.add_page(seite)
    ziel = io.BytesIO()
    schreiber.write(ziel)
    return ziel.getvalue()


def _zeilen(seite) -> list[str]:
    """Zeilen von oben nach unten. Eine große Lücke wird zum Tabulator, damit Spalten getrennt bleiben."""
    zeilen = []
    for zeile in cluster_objects(seite.extract_words(x_tolerance_ratio=0.15), "top", 3):
        zeile = sorted(zeile, key=lambda w: w["x0"])
        text = zeile[0]["text"]
        for links, rechts in pairwise(zeile):
            text += ("\t" if rechts["x0"] - links["x1"] > SPALTENLUECKE else " ") + rechts["text"]
        zeilen.append(text)
    return zeilen


def textebene(pdf: bytes) -> str:
    with pdfplumber.open(io.BytesIO(pdf)) as dokument:
        return "\n".join(zeile for seite in dokument.pages for zeile in _zeilen(seite))
