"""Leser mit lokalem Sprachmodell über Ollama. Bekommt denselben Text wie die Regeln und gibt dieselben Felder zurück.

Anweisung und Schema sind nur an den Vorlagen der Seite "entwicklung" erprobt (siehe korpus.py).
"""

import hashlib
import json
import re
import urllib.request
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .felder import FELDER, Wert

ANWEISUNG = """Du liest Rechnungen aus. Unten steht der Text einer Rechnung, Spalten sind durch Tabulatoren getrennt.
Gib die Felder als JSON zurück. Schreibe Namen und Nummern genau so ab, wie sie dastehen,
auch die Anrede ("Herrn" bleibt "Herrn").
Steht ein Wert nicht in der Rechnung, gib null zurück. Rate nicht.

rechnungsnummer: Nummer dieser Rechnung oder Gutschrift, nicht Kunden-, Bestell- oder Lieferscheinnummer
rechnungsdatum: Ausstellungsdatum als JJJJ-MM-TT
waehrung: dreistelliger Code, zum Beispiel EUR
faelligkeit: Datum, bis zu dem ohne Skonto gezahlt werden muss, als JJJJ-MM-TT, nur wenn ein Datum dasteht
verkaeufer_name: Name des Rechnungsstellers ohne Anschrift
verkaeufer_ustid: Umsatzsteuer-Identifikationsnummer des Rechnungsstellers, nicht die Steuernummer
kaeufer_name: Name des Rechnungsempfängers ohne Anschrift
iban: IBAN des Kontos, auf das gezahlt wird
netto: Gesamtsumme ohne Umsatzsteuer
steuer: gesamte Umsatzsteuer, bei mehreren Steuersätzen die Summe
brutto: Gesamtsumme mit Umsatzsteuer
zahlbetrag: noch zu zahlender Betrag nach Abzug von Anzahlungen, ohne eigene Angabe gleich brutto

Beträge als Zahl mit Punkt vor den Nachkommastellen und ohne Tausendertrennzeichen, zum Beispiel 1980.00."""

SCHEMA = {
    "type": "object",
    "properties": {
        f: {"type": ["number" if art == "betrag" else "string", "null"]} for f, (_, _, art) in FELDER.items()
    },
    "required": list(FELDER),
}


def _wert(feld: str, roh: object) -> Wert | None:
    """Unlesbare Angaben gelten als nicht gefunden."""
    if not isinstance(roh, str | int | Decimal) or not (text := str(roh).strip()) or text.lower() == "null":
        return None
    art = FELDER[feld][2]
    try:
        if art == "datum":
            return date.fromisoformat(text)
        if art == "betrag":
            zahl = Decimal(re.sub(r"\s|€|EUR", "", text))
            return zahl if zahl.is_finite() else None
    except ValueError, InvalidOperation:
        return None
    return text


def felder_aus(antwort: str) -> dict[str, Wert]:
    try:
        roh = json.loads(antwort, parse_float=Decimal)
    except json.JSONDecodeError:
        return {}
    if not isinstance(roh, dict):
        return {}
    return {feld: wert for feld in FELDER if (wert := _wert(feld, roh.get(feld))) is not None}


@dataclass(frozen=True)
class Modell:
    """Aufrufbar wie lies_text. Antworten bleiben im Ablageordner, ein abgebrochener Lauf geht dort weiter."""

    name: str
    adresse: str = "http://127.0.0.1:11434"
    ablage: Path = Path("daten/antworten")

    def _anfrage(self, text: str) -> dict:
        return {
            "model": self.name,
            "messages": [{"role": "system", "content": ANWEISUNG}, {"role": "user", "content": text}],
            "format": SCHEMA,
            "think": False,
            "stream": False,
            "options": {"temperature": 0, "seed": 1, "num_ctx": 8192, "num_predict": 800},
        }

    def _datei(self, text: str) -> Path:
        schluessel = json.dumps(self._anfrage(text), sort_keys=True).encode()
        return self.ablage / f"{hashlib.sha256(schluessel).hexdigest()}.json"

    def antwort(self, text: str) -> dict:
        datei = self._datei(text)
        if datei.exists():
            return json.loads(datei.read_text(encoding="utf-8"))
        anfrage = urllib.request.Request(
            f"{self.adresse}/api/chat",
            json.dumps(self._anfrage(text)).encode(),
            {"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(anfrage, timeout=600) as r:
            roh = json.load(r)
        ergebnis = {
            "antwort": roh["message"]["content"],
            "sekunden": (roh.get("prompt_eval_duration", 0) + roh.get("eval_duration", 0)) / 1e9,
        }
        self.ablage.mkdir(parents=True, exist_ok=True)
        neu = datei.with_suffix(".neu")
        neu.write_text(json.dumps(ergebnis, ensure_ascii=False), encoding="utf-8")
        neu.replace(datei)
        return ergebnis

    def __call__(self, text: str) -> dict[str, Wert]:
        return felder_aus(self.antwort(text)["antwort"])
