"""Befehle: "bericht" misst den Korpus, "lies" zeigt die Felder einer einzelnen Rechnung."""

import argparse
import logging
from pathlib import Path

from .bericht import schreibe
from .felder import FELDER
from .korpus import faelle
from .regeln import lies_text
from .sichtbar import ohne_anhaenge, textebene
from .wahrheit import KeineWahrheit, lies_xml, xml_aus_pdf


def _lies(pfad: Path) -> None:
    pdf = pfad.read_bytes()
    gelesen = lies_text(textebene(ohne_anhaenge(pdf)))
    try:
        wahr = lies_xml(xml_aus_pdf(pdf)[1])
    except KeineWahrheit as grund:
        print(f"Keine XML zum Vergleich: {grund}")
        wahr = {}
    print(f"{'Feld':<22}{'aus dem PDF':<40}aus der XML")
    for feld, (anzeige, _, _) in FELDER.items():
        soll = " oder ".join(map(str, wahr.get(feld, ["–"])))
        print(f"{anzeige:<22}{str(gelesen.get(feld, '–')):<40}{soll}")


def main() -> None:
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    logging.getLogger("pdfminer").setLevel(logging.ERROR)
    parser = argparse.ArgumentParser(prog="e-rechnungs-leser", description=__doc__)
    befehle = parser.add_subparsers(dest="befehl", required=True)
    b = befehle.add_parser("bericht", help="Trefferquote über den Korpus messen")
    b.add_argument("--korpus", type=Path, default=Path("daten/zugferd-corpus"))
    b.add_argument("--ziel", type=Path, default=Path("ergebnisse/regeln.md"))
    lies = befehle.add_parser("lies", help="eine Rechnung lesen und mit ihrer XML vergleichen")
    lies.add_argument("pdf", type=Path)
    a = parser.parse_args()
    if a.befehl == "lies":
        _lies(a.pdf)
        return
    gefunden = faelle(a.korpus)
    if not gefunden:
        parser.error(f"keine PDFs unter {a.korpus}, siehe README, Abschnitt Testdaten")
    a.ziel.parent.mkdir(parents=True, exist_ok=True)
    a.ziel.write_text(schreibe(gefunden, lies_text, "Regeln ohne KI"), encoding="utf-8")
    print(f"geschrieben: {a.ziel}")


if __name__ == "__main__":
    main()
