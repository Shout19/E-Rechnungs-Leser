"""Schreibt die Messung als Markdown."""

from concurrent.futures import ProcessPoolExecutor
from functools import partial

from .felder import FELDER
from .korpus import Fall
from .messung import Ergebnis, Leser, miss, ohne_doppelte, quote, quote_je_vorlage


def _prozent(wert: float | None) -> str:
    return "–" if wert is None else f"{100 * wert:.0f} %"


def _tabelle(ergebnisse: list[Ergebnis]) -> list[str]:
    zeilen = [
        "| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |",
        "|---|--:|--:|--:|--:|--:|--:|",
    ]
    for feld, (anzeige, nummer, _) in [*FELDER.items(), (None, ("**Alle Felder**", "", ""))]:
        q = quote(ergebnisse, feld)
        if not q.alle:
            continue
        name = f"{anzeige} ({nummer})" if nummer else anzeige
        sichtbar = _prozent(q.sichtbar / q.alle)
        zeilen.append(
            f"| {name} | {q.alle} | {q.richtig} | {q.falsch} | {q.fehlt} | {_prozent(q.quote)} | {sichtbar} |"
        )
    return zeilen


def _abschnitt(titel: str, ergebnisse: list[Ergebnis]) -> list[str]:
    vorlagen = {e.fall.vorlage for e in ergebnisse}
    return [
        f"### {titel}",
        "",
        f"{len(ergebnisse)} verschiedene Rechnungen aus {len(vorlagen)} Vorlagen. "
        f"Mittel je Vorlage: {_prozent(quote_je_vorlage(ergebnisse))}.",
        "",
        *_tabelle(ergebnisse),
        "",
    ]


def messe(faelle: list[Fall], leser: Leser, prozesse: int = 4) -> list[Ergebnis]:
    with ProcessPoolExecutor(prozesse) as pool:
        return list(pool.map(partial(miss, leser=leser), faelle))


def schreibe(alle: list[Ergebnis], name: str, hinweis: str = "") -> str:
    gut = [e for e in alle if not e.fall.fehlerhaft]
    messbar = ohne_doppelte([e for e in gut if not e.ohne_wahrheit])
    zeilen = [
        f"# Trefferquote: {name}",
        "",
        *([hinweis, ""] if hinweis else []),
        f"{len(gut)} PDFs ohne Fehlerabsicht, davon {sum(1 for e in gut if e.ohne_wahrheit)} nicht messbar. "
        f"Nach Abzug textgleicher Dateien bleiben {len(messbar)}.",
        "",
    ]
    for seite, satz in (
        ("test", "Testdaten (beim Schreiben der Regeln nicht angesehen)"),
        ("entwicklung", "Entwicklungsdaten (daran sind die Regeln gebaut, nur zum Vergleich)"),
    ):
        if not any(e.fall.seite == seite for e in messbar):
            continue
        zeilen += [f"## {satz}", ""]
        for art, titel in (("gestaltet", "Gestaltete Rechnungen"), ("stylesheet", "Stylesheet-Ausdrucke der XML")):
            auswahl = [e for e in messbar if e.fall.seite == seite and e.fall.darstellung == art]
            zeilen += _abschnitt(titel, auswahl)

    zeilen += ["## Nicht messbar", "", "| Datei | Grund |", "|---|---|"]
    zeilen += [f"| `{e.fall.name}` | {e.ohne_wahrheit} |" for e in gut if e.ohne_wahrheit]
    zeilen += [
        "",
        "## Absichtlich fehlerhafte Dateien",
        "",
        "Sie zählen in keiner Quote oben. „Abweichend“ heißt: Der Leser las etwas anderes, als in der XML steht.",
        "",
        "| Datei | XML | richtig | abweichend | nicht gefunden |",
        "|---|---|--:|--:|--:|",
    ]
    for e in (e for e in alle if e.fall.fehlerhaft):
        q = quote([e])
        werte = "– | – | –" if e.ohne_wahrheit else f"{q.richtig} | {q.falsch} | {q.fehlt}"
        zeilen.append(f"| `{e.fall.name}` | {e.ohne_wahrheit or 'lesbar'} | {werte} |")
    return "\n".join(zeilen) + "\n"
