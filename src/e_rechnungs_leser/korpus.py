"""Findet die Testdateien und ordnet sie einer Vorlage, einem Fehlerstatus und einer Seite (Entwicklung, Test) zu.

Dieselbe Musterrechnung liegt im ZUGFeRD-Korpus in mehreren Versionen. Geteilt wird deshalb nach Vorlage,
nicht nach Datei, sonst stünde dieselbe Rechnung auf beiden Seiten.
"""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

_AWV = re.compile(r"^(zugferd_\d+p\d+_)?(basic-wl|basic|comfort|extended|en16931|xrechnung|minimum)(_|$)", re.I)
# Varianten desselben Inhalts. Schlüssel: Anfang des Namens nach Abzug von Version und Profil.
_ZUSAMMEN = {
    "einfach": "awv-einfach",
    "1_teilrechnung": "awv-teilrechnung",
    "2_teilrechnung": "awv-teilrechnung",
    "elektronischeadresse": "awv-miete",  # im Korpus teils textgleich mit Miete
    "elektron": "awv-elektron",
    "betriebskostenabrechnung": "awv-betriebskosten",
    "reisekostenabrechnung": "awv-reisekosten",
    "innergemeinsch": "awv-innergemeinschaftlich",
    "buchungshilfe": "awv-kurzprofil",
    "minimum": "awv-kurzprofil",
}


@dataclass(frozen=True)
class Fall:
    pfad: Path
    name: str  # relativer Pfad im Korpus
    vorlage: str
    seite: str  # "entwicklung" oder "test"
    darstellung: str  # "gestaltet" oder "stylesheet" (Ausdruck der XML-Felder, siehe README)
    fehlerhaft: bool  # liegt im Korpus in einem fail-Ordner


def vorlage_von(name: str) -> str:
    teile = name.split("/")
    stamm = teile[-1].rsplit(".", 1)[0]
    if "FNFE-factur-x-examples" in teile:
        return "fnfe"
    if stamm.startswith("additional-data-sample"):
        return "awv-warenrechnung"  # textgleich mit der AWV-Warenrechnung
    if _AWV.match(stamm):
        rest = _AWV.sub("", stamm).lower() or "minimum"
        if rest == "rechnung":
            rest = "minimum"
        for anfang, vorlage in _ZUSAMMEN.items():
            if rest.startswith(anfang):
                return vorlage
        return "awv-" + rest
    if "fully_compliant" in stamm:
        return "einzel-fully-compliant"
    if "Mustang" in name or "mustang" in name or stamm.startswith("factur-x-invalid"):
        return "mustang"
    return "einzel-" + stamm.lower()


def seite_von(vorlage: str) -> str:
    """Fester, vom Inhalt unabhängiger Entscheid. Nie von Hand umsortieren, um Ergebnisse zu verbessern."""
    return "test" if hashlib.sha256(vorlage.encode()).digest()[0] % 2 else "entwicklung"


def darstellung_von(name: str) -> str:
    """Die AWV-Muster ab Version 2 sind keine gestalteten Rechnungen, sondern ein Stylesheet-Ausdruck der XML."""
    stamm = name.split("/")[-1]
    awv_neu = _AWV.match(stamm) and not stamm.lower().startswith("zugferd_1p0")
    return "stylesheet" if awv_neu else "gestaltet"


def faelle(wurzel: Path) -> list[Fall]:
    ergebnis = []
    for pfad in sorted(p for p in wurzel.rglob("*") if p.suffix.lower() == ".pdf"):
        name = pfad.relative_to(wurzel).as_posix()
        vorlage = vorlage_von(name)
        ergebnis.append(Fall(pfad, name, vorlage, seite_von(vorlage), darstellung_von(name), "/fail/" in f"/{name}"))
    return ergebnis
