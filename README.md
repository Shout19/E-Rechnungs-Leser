# E-Rechnungs-Leser

Wie gut liest ein Programm eine Rechnung, wenn es nur das sichtbare PDF bekommt? ZUGFeRD-Rechnungen beantworten das ohne Handarbeit: In ihnen steckt dieselbe Rechnung noch einmal als XML. Dieses Projekt entfernt die XML, liest das übrige PDF und vergleicht jedes Feld mit dem Wert aus der XML.

Verglichen werden zwei Verfahren: Regeln ohne KI (Suchwörter und Muster) und ein kleines Sprachmodell, das auf dem eigenen Rechner läuft (Qwen 3.5 mit 4 Milliarden Parametern über Ollama). Keine Rechnung verlässt den Rechner.

## Ergebnis

Alle Felder auf Testdaten, die beim Entwickeln nicht angesehen wurden:

| Gestaltete Rechnungen (14 aus 7 Vorlagen) | richtig | falsch | nicht gefunden |
|---|--:|--:|--:|
| Regeln ohne KI | 67 % | 7 % | 26 % |
| Qwen 3.5 4B, lokal | **79 %** | 15 % | 6 % |

**Das Modell findet mehr, liegt aber auch doppelt so oft falsch** (23 statt 11 von 155 Feldern). Die Regeln lassen ein Feld eher leer, das Modell trägt eher einen falschen Wert ein. Ohne Kontrolle, etwa ob Netto plus Steuer den Bruttobetrag ergibt, sollte man keinem von beiden Beträge überlassen.

| Feld (gestaltete Testrechnungen) | Regeln | Modell |
|---|--:|--:|
| Rechnungsnummer | **86 %** | 79 % |
| Rechnungsdatum | 92 % | 92 % |
| Währung | 100 % | 100 % |
| Fälligkeit | 40 % | **80 %** |
| Verkäufer | 79 % | **93 %** |
| USt-IdNr. Verkäufer | **91 %** | 27 % |
| Käufer | 43 % | **79 %** |
| IBAN | 100 % | 100 % |
| Summe ohne USt. | **79 %** | 64 % |
| USt.-Betrag | 43 % | **93 %** |
| Summe mit USt. | 36 % | **71 %** |
| Zahlbetrag | 29 % | **71 %** |

Regeln sind stark bei Kennungen mit festem Muster, das Modell bei Namen und Summen mit wechselnder Beschriftung.

Rechenzeit des Modells: 3,6 Sekunden je Rechnung (Median, RTX 3060 Ti, der Rechner war nebenbei ausgelastet). Die Regeln brauchen kein Modell und keine Grafikkarte.

Auf 54 weiteren Testdateien, die nur ein Ausdruck der XML-Felder sind, erreichen die Regeln 94 % und das Modell 96 %. Alle Tabellen: [Regeln](ergebnisse/regeln.md), [Modell](ergebnisse/qwen3.5-4b.md).

## Wie gemessen wird

- **Zwölf Felder** nach EN 16931, von der Rechnungsnummer bis zum Zahlbetrag. Positionen fehlen noch. Bewertet wird ein Feld nur, wenn es in der XML steht.
- **Der Leser sieht die XML nie.** Er bekommt ein neu geschriebenes PDF, das nur die Seiten enthält. Ein Test sucht in allen Datenströmen nach Resten.
- **Strenger Vergleich.** Nur Leerzeichen, Satzzeichen und Großschreibung sind egal. „Au bon moulin SARL“ statt „Au bon moulin“ zählt als falsch.
- **Aufteilung nach Vorlage.** Dieselbe Musterrechnung liegt im Korpus in mehreren Versionen. Alle Varianten landen auf derselben Seite (Entwicklung oder Test), ein Hash entscheidet. Textgleiche PDFs zählen einmal.
- **Gestaltet und Stylesheet getrennt.** Die AWV-Muster ab Version 2 sind keine gestalteten Rechnungen, sondern ein Ausdruck der XML-Felder. Alle sehen gleich aus, deshalb sind Entwicklung und Test dort nicht unabhängig.
- **Fremde XML.** Zwei Dateien im Ordner `correct` tragen die XML einer anderen Rechnung. Stehen weder Rechnungsnummer noch Bruttosumme der XML im PDF, zählt die Datei nicht.
- **Absichtlich fehlerhafte Dateien** (Ordner `fail`) stehen in einer eigenen Tabelle.

Beide Verfahren wurden vor ihrer ersten Messung der Testseite committet und seitdem nicht geändert: die Regeln in `cf7fae7`, die Anweisung für das Modell in `4103b9c`. Nachgebessert wurde danach nur die Spalte „Wert steht im PDF“.

## Grenzen

- 14 gestaltete Testrechnungen sind wenig. Ein einzelnes Feld verschiebt die Quote um 0,6 Punkte, eine einzelne Vorlage um mehrere Punkte.
- Die Testdateien sind öffentlich. Ob das Modell sie aus seinem Training kennt, lässt sich nicht ausschließen.
- Gemessen wurde ein Modell mit einer Anweisung. Andere Modelle können besser oder schlechter abschneiden.
- Beide Verfahren bekommen den Text aus dem PDF, kein Bild.
- Es sind Musterrechnungen, keine echten. Über Scans und Fotos sagt die Zahl nichts.
- Das Programm prüft nicht, ob eine E-Rechnung gültig ist. Dafür gibt es das Prüftool der KoSIT.

## Benutzen

```sh
mkdir -p daten
git clone --depth 1 https://github.com/ZUGFeRD/corpus daten/zugferd-corpus
git clone --depth 1 https://github.com/itplr-kosit/xrechnung-testsuite daten/xrechnung-testsuite

uv run e-rechnungs-leser bericht             # Messung der Regeln, wenige Sekunden
uv run e-rechnungs-leser lies rechnung.pdf   # eine Rechnung, PDF und XML nebeneinander
uv run pytest
```

Mit Modell, dafür muss [Ollama](https://ollama.com) laufen:

```sh
ollama pull qwen3.5:4b                       # 3,3 GB
uv run e-rechnungs-leser bericht --modell qwen3.5:4b
uv run e-rechnungs-leser lies rechnung.pdf --modell qwen3.5:4b
```

Antworten des Modells liegen danach in `daten/antworten`, ein abgebrochener Lauf macht dort weiter.

Gemessen mit `ZUGFeRD/corpus` `02d4b56` und `xrechnung-testsuite` `1ce1daf` (beide Apache-2.0, nicht im Repo enthalten). Modell: `qwen3.5:4b`, Ollama 0.40.25, Temperatur 0.

## Aufbau

| Datei | Aufgabe |
|---|---|
| `korpus.py` | findet die PDFs, ordnet Vorlage und Seite zu |
| `wahrheit.py` | holt die XML aus dem PDF, liest CII und UBL |
| `sichtbar.py` | entfernt alle Anhänge, liest die Textebene |
| `regeln.py` | der Leser ohne KI |
| `modell.py` | der Leser mit lokalem Modell über Ollama |
| `messung.py`, `bericht.py` | Vergleich, Quoten, Tabelle |

Ein anderer Leser ist eine Funktion, die Text nimmt und die Felder aus `felder.py` zurückgibt.

Der CII- und der UBL-Leser werden an der XRechnung-Testsuite gegeneinander geprüft: 40 Rechnungen liegen dort in beiden Formaten vor, 34 ergeben dasselbe. Die sechs Unterschiede stehen schon in den Originalen und sind im Test einzeln benannt.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
