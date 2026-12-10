"""Die verglichenen Felder und ihre Normalform."""

import re
from datetime import date
from decimal import Decimal

# Name im Programm -> (Anzeigename, Nummer des Geschäftsbegriffs in EN 16931, Art)
FELDER = {
    "rechnungsnummer": ("Rechnungsnummer", "BT-1", "kennung"),
    "rechnungsdatum": ("Rechnungsdatum", "BT-2", "datum"),
    "waehrung": ("Währung", "BT-5", "kennung"),
    "faelligkeit": ("Fälligkeit", "BT-9", "datum"),
    "verkaeufer_name": ("Verkäufer", "BT-27", "name"),
    "verkaeufer_ustid": ("USt-IdNr. Verkäufer", "BT-31", "kennung"),
    "kaeufer_name": ("Käufer", "BT-44", "name"),
    "iban": ("IBAN", "BT-84", "kennung"),
    "netto": ("Summe ohne USt.", "BT-109", "betrag"),
    "steuer": ("USt.-Betrag", "BT-110", "betrag"),
    "brutto": ("Summe mit USt.", "BT-112", "betrag"),
    "zahlbetrag": ("Zahlbetrag", "BT-115", "betrag"),
}

Wert = str | date | Decimal


def normal(feld: str, wert: Wert) -> str:
    """Vergleichsform. Streng: kein Ähnlichkeitsmaß, nur Leerzeichen, Satzzeichen und Großschreibung fallen weg."""
    art = FELDER[feld][2]
    if art == "betrag":
        return f"{Decimal(wert):.2f}"
    if art == "datum":
        return wert.isoformat()
    if art == "name":
        return re.sub(r"[\W_]+", "", str(wert)).casefold()
    return re.sub(r"\s+", "", str(wert)).upper()
