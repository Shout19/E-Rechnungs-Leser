# E-Rechnungs-Leser

Wie gut liest ein Programm eine Rechnung, wenn es nur das sichtbare PDF bekommt? ZUGFeRD-Rechnungen beantworten das ohne Handarbeit: In ihnen steckt dieselbe Rechnung noch einmal als XML. Dieses Projekt entfernt die XML, liest das übrige PDF und vergleicht jedes Feld mit dem Wert aus der XML.

Stand: Vergleichswert ohne KI (Textebene des PDFs plus Regeln). Ein lokales Modell und Texterkennung für Scans sollen sich später daran messen.

## Ergebnis

Trefferquote auf Testdaten, die beim Schreiben der Regeln nicht angesehen wurden:

| | Rechnungen | Vorlagen | Felder richtig | Wert steht überhaupt im PDF |
|---|--:|--:|--:|--:|
| Gestaltete Rechnungen | 14 | 7 | **67 %** | 93 % |
| Stylesheet-Ausdrucke der XML | 54 | 14 | 94 % | 100 % |

Die Tabelle je Feld steht in [ergebnisse/regeln.md](ergebnisse/regeln.md). Aussagekräftig ist die erste Zeile. Regeln finden Kennungen gut (IBAN, Rechnungsnummer, USt-IdNr.) und scheitern an Summen und Namen, sobald die Beschriftung anders lautet oder anders steht.

## Wie gemessen wird

- **Zwölf Felder** nach EN 16931, von der Rechnungsnummer bis zum Zahlbetrag. Positionen fehlen noch. Bewertet wird ein Feld nur, wenn es in der XML steht.
- **Der Leser sieht die XML nie.** Er bekommt ein neu geschriebenes PDF, das nur die Seiten enthält. Ein Test sucht in allen Datenströmen nach Resten.
- **Strenger Vergleich.** Nur Leerzeichen, Satzzeichen und Großschreibung sind egal. „Au bon moulin SARL“ statt „Au bon moulin“ zählt als falsch.
- **Aufteilung nach Vorlage.** Dieselbe Musterrechnung liegt im Korpus in mehreren Versionen. Alle Varianten landen auf derselben Seite (Entwicklung oder Test), ein Hash entscheidet. Textgleiche PDFs zählen einmal.
- **Gestaltet und Stylesheet getrennt.** Die AWV-Muster ab Version 2 sind keine gestalteten Rechnungen, sondern ein Ausdruck der XML-Felder. Alle sehen gleich aus, deshalb sind Entwicklung und Test dort nicht unabhängig.
- **Fremde XML.** Zwei Dateien im Ordner `correct` tragen die XML einer anderen Rechnung. Stehen weder Rechnungsnummer noch Bruttosumme der XML im PDF, zählt die Datei nicht.
- **Absichtlich fehlerhafte Dateien** (Ordner `fail`) stehen in einer eigenen Tabelle.

Die Regeln wurden vor der ersten Messung der Testseite committet (`fcea78a`) und seitdem nicht geändert. Nachgebessert wurde danach nur die Spalte „Wert steht im PDF“.

## Grenzen

- 14 gestaltete Testrechnungen sind wenig. Ein einzelnes Feld verschiebt die Quote um 0,6 Punkte, eine einzelne Vorlage um mehrere Punkte.
- Es sind Musterrechnungen, keine echten. Über Scans und Fotos sagt die Zahl nichts.
- Das Programm prüft nicht, ob eine E-Rechnung gültig ist. Dafür gibt es das Prüftool der KoSIT.

## Benutzen

```sh
mkdir -p daten
git clone --depth 1 https://github.com/ZUGFeRD/corpus daten/zugferd-corpus
git clone --depth 1 https://github.com/itplr-kosit/xrechnung-testsuite daten/xrechnung-testsuite

uv run e-rechnungs-leser bericht             # Messung, etwa 20 Sekunden
uv run e-rechnungs-leser lies rechnung.pdf   # eine Rechnung, PDF und XML nebeneinander
uv run pytest
```

Gemessen mit `ZUGFeRD/corpus` `02d4b56` und `xrechnung-testsuite` `1ce1daf` (beide Apache-2.0, nicht im Repo enthalten).

## Aufbau

| Datei | Aufgabe |
|---|---|
| `korpus.py` | findet die PDFs, ordnet Vorlage und Seite zu |
| `wahrheit.py` | holt die XML aus dem PDF, liest CII und UBL |
| `sichtbar.py` | entfernt alle Anhänge, liest die Textebene |
| `regeln.py` | der Leser ohne KI |
| `messung.py`, `bericht.py` | Vergleich, Quoten, Tabelle |

Ein anderer Leser ist eine Funktion, die Text nimmt und die Felder aus `felder.py` zurückgibt.

Der CII- und der UBL-Leser werden an der XRechnung-Testsuite gegeneinander geprüft: 40 Rechnungen liegen dort in beiden Formaten vor, 34 ergeben dasselbe. Die sechs Unterschiede stehen schon in den Originalen und sind im Test einzeln benannt.
