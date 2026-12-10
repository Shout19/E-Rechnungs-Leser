"""Vergleicht einen Leser Feld für Feld mit der XML und rechnet die Trefferquoten aus."""

import re
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import Decimal

from .felder import FELDER, normal
from .korpus import Fall
from .sichtbar import ohne_anhaenge, textebene
from .wahrheit import KeineWahrheit, lies_xml, xml_aus_pdf

MONATE = "januar februar märz april mai juni juli august september oktober november dezember".split()
RICHTIG, FALSCH, FEHLT = "richtig", "falsch", "fehlt"
Leser = Callable[[str], dict]


@dataclass
class Ergebnis:
    fall: Fall
    text: str = ""
    urteile: dict[str, str] = field(default_factory=dict)  # Feld -> richtig, falsch, fehlt
    sichtbar: set[str] = field(default_factory=set)  # Felder, deren wahrer Wert im PDF steht
    details: dict[str, tuple] = field(default_factory=dict)  # Feld -> (gelesen, wahr)
    ohne_wahrheit: str | None = None  # Grund, wenn die XML nicht lesbar ist


def vergleiche(gelesen: dict, wahr: dict) -> dict[str, str]:
    """Bewertet werden nur Felder, die in der XML stehen."""
    urteile = {}
    for feld, werte in wahr.items():
        if feld not in gelesen:
            urteile[feld] = FEHLT
        else:
            treffer = normal(feld, gelesen[feld]) in {normal(feld, w) for w in werte}
            urteile[feld] = RICHTIG if treffer else FALSCH
    return urteile


def steht_im_text(feld: str, wert, text: str) -> bool:
    """Ist der wahre Wert überhaupt sichtbar? Unabhängig vom Leser, daher eine Obergrenze für jeden Leser."""
    if FELDER[feld][2] == "betrag":
        return abs(Decimal(wert)) in zahlen_im_text(text)
    if FELDER[feld][2] == "datum":
        monat = MONATE[wert.month - 1]
        formen = [f"{wert.day}.{wert.month}.{wert.year}", f"{wert.day}.{monat}{wert.year}"]
        formen += map(wert.strftime, ("%d.%m.%Y", "%d.%m.%y", "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"))
        # Manche PDFs haben Lücken mitten im Datum, deshalb ist zwischen den Zeichen Leerraum erlaubt.
        return any(re.search(r"(?<!\d)" + r"\s*".join(map(re.escape, f)) + r"(?!\d)", text, re.I) for f in formen)
    if feld == "waehrung" and wert == "EUR" and "€" in text:
        return True
    return kern(str(wert)) in kern(text)


def kern(text: str) -> str:
    return re.sub(r"[\W_]+", "", text).casefold()


def zahlen_im_text(text: str) -> set[Decimal]:
    roh = re.findall(r"\d+(?:[., ]\d{3})*(?:[.,]\d{1,4})?", text)
    werte = set()
    for z in roh:
        z = z.replace(" ", "").replace(",", ".")
        ganz, punkt, rest = z.rpartition(".")
        werte.add(Decimal(f"{ganz.replace('.', '')}.{rest}") if punkt else Decimal(z))
    return werte


def gehoert_zusammen(wahr: dict, text: str) -> bool:
    """Einzelne Dateien im Korpus tragen die XML einer anderen Rechnung. Dann ist die XML keine Wahrheit.

    Als zusammengehörig gilt, wenn Rechnungsnummer oder Bruttosumme aus der XML im PDF stehen.
    """
    return any(steht_im_text(f, w, text) for f in ("rechnungsnummer", "brutto") for w in wahr.get(f, []))


def miss(fall: Fall, leser: Leser) -> Ergebnis:
    pdf = fall.pfad.read_bytes()
    try:
        wahr = lies_xml(xml_aus_pdf(pdf)[1])
    except KeineWahrheit as grund:
        return Ergebnis(fall, ohne_wahrheit=str(grund))
    text = textebene(ohne_anhaenge(pdf))
    if not gehoert_zusammen(wahr, text):
        return Ergebnis(fall, text, ohne_wahrheit="XML gehört zu einer anderen Rechnung als das sichtbare PDF")
    gelesen = leser(text)
    sichtbar = {f for f, werte in wahr.items() if any(steht_im_text(f, w, text) for w in werte)}
    details = {f: (gelesen.get(f), w) for f, w in wahr.items()}
    return Ergebnis(fall, text, vergleiche(gelesen, wahr), sichtbar, details)


def ohne_doppelte(ergebnisse: list[Ergebnis]) -> list[Ergebnis]:
    """Textgleiche PDFs zählen einmal. Es bleibt das mit den meisten Feldern in der XML."""
    beste: dict[str, Ergebnis] = {}
    for e in ergebnisse:
        schluessel = "".join(e.text.split())
        if schluessel not in beste or len(e.urteile) > len(beste[schluessel].urteile):
            beste[schluessel] = e
    return list(beste.values())


@dataclass(frozen=True)
class Quote:
    richtig: int
    falsch: int
    fehlt: int
    sichtbar: int  # wahrer Wert steht im PDF

    @property
    def alle(self) -> int:
        return self.richtig + self.falsch + self.fehlt

    @property
    def quote(self) -> float | None:
        return self.richtig / self.alle if self.alle else None


def quote(ergebnisse: list[Ergebnis], feld: str | None = None) -> Quote:
    """Quote eines Feldes oder, ohne Angabe, über alle Felder."""
    urteile = [u for e in ergebnisse for f, u in e.urteile.items() if feld in (None, f)]
    sichtbar = sum(1 for e in ergebnisse for f in e.sichtbar if feld in (None, f))
    return Quote(urteile.count(RICHTIG), urteile.count(FALSCH), urteile.count(FEHLT), sichtbar)


def quote_je_vorlage(ergebnisse: list[Ergebnis]) -> float | None:
    """Mittel über die Vorlagen. Eine Vorlage mit zehn Varianten zählt so viel wie eine mit einer."""
    gruppen = defaultdict(list)
    for e in ergebnisse:
        gruppen[e.fall.vorlage].append(e)
    quoten = [q for g in gruppen.values() if (q := quote(g).quote) is not None]
    return sum(quoten) / len(quoten) if quoten else None


__all__ = ["FELDER", "Ergebnis", "Quote", "miss", "ohne_doppelte", "quote", "quote_je_vorlage", "vergleiche"]
