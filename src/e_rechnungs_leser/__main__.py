"""Befehle: "bericht" misst den Korpus, "lies" zeigt die Felder einer einzelnen Rechnung."""

import argparse
import logging
import re
from pathlib import Path
from statistics import median

from .bericht import messe, schreibe
from .felder import FELDER
from .korpus import faelle
from .messung import Leser
from .modell import Modell
from .regeln import lies_text
from .sichtbar import ohne_anhaenge, textebene
from .wahrheit import KeineWahrheit, lies_xml, xml_aus_pdf


def _still() -> None:
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    logging.getLogger("pdfminer").setLevel(logging.ERROR)


def _lies(pfad: Path, leser: Leser) -> None:
    pdf = pfad.read_bytes()
    gelesen = leser(textebene(ohne_anhaenge(pdf)))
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
    _still()
    parser = argparse.ArgumentParser(prog="e-rechnungs-leser", description=__doc__)
    befehle = parser.add_subparsers(dest="befehl", required=True)
    b = befehle.add_parser("bericht", help="Trefferquote über den Korpus messen")
    b.add_argument("--korpus", type=Path, default=Path("daten/zugferd-corpus"))
    b.add_argument("--ziel", type=Path, help="Standard: ergebnisse/<Verfahren>.md")
    b.add_argument("--seite", choices=("entwicklung", "test"), help="nur eine Seite messen")
    lies = befehle.add_parser("lies", help="eine Rechnung lesen und mit ihrer XML vergleichen")
    lies.add_argument("pdf", type=Path)
    for befehl in (b, lies):
        befehl.add_argument("--modell", help="Ollama-Modell statt der Regeln, zum Beispiel qwen3.5:4b")
        befehl.add_argument("--ollama", default="http://127.0.0.1:11434", help="Adresse des Ollama-Servers")
    a = parser.parse_args()
    leser = Modell(a.modell, a.ollama) if a.modell else lies_text
    if a.befehl == "lies":
        _lies(a.pdf, leser)
        return
    gefunden = [f for f in faelle(a.korpus) if a.seite in (None, f.seite)]
    if not gefunden:
        parser.error(f"keine PDFs unter {a.korpus}, siehe README, Abschnitt „Selbst ausprobieren“")
    name = f"{a.modell} über Ollama" if a.modell else "Regeln ohne KI"
    ziel = a.ziel or Path("ergebnisse", re.sub(r"[^\w.-]+", "-", a.modell or "regeln") + ".md")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ergebnisse = messe(gefunden, leser)
    hinweis = ""
    if a.modell:
        dauer = median(leser.antwort(e.text)["sekunden"] for e in ergebnisse if e.urteile)
        hinweis = f"Rechenzeit des Modells je Rechnung: {dauer:.1f} Sekunden (Median)."
    ziel.write_text(schreibe(ergebnisse, name, hinweis), encoding="utf-8")
    print(f"geschrieben: {ziel}")


if __name__ == "__main__":
    main()
