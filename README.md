# E-Rechnungs-Leser

Wie gut liest ein Programm eine Rechnung, wenn es nur das PDF bekommt? Um das zu messen, braucht man normalerweise viele Rechnungen und jemanden, der alle Werte von Hand abtippt.

Bei ZUGFeRD-Rechnungen geht es einfacher. In diesen PDFs steckt dieselbe Rechnung noch einmal als XML, also als Datensatz für Maschinen. Die Lösung liegt quasi bei. Dieses Projekt entfernt die XML, liest nur das sichtbare PDF und vergleicht danach jedes Feld mit der XML.

Zwei Verfahren treten gegeneinander an:

- **Regeln ohne KI:** feste Suchwörter und Muster.
- **Ein kleines Sprachmodell:** Qwen 3.5 mit 4 Milliarden Parametern. Es läuft über Ollama auf dem eigenen Rechner, keine Rechnung geht ins Internet.

## Wer liest besser?

Das Modell, aber mit einem Haken. Gemessen habe ich an 14 gestalteten Rechnungen aus 7 Vorlagen. Keine davon wurde beim Entwickeln angesehen.

| | richtig | falsch | nicht gefunden |
|---|--:|--:|--:|
| Regeln ohne KI | 67 % | 7 % | 26 % |
| Qwen 3.5 4B, lokal | **79 %** | 15 % | 6 % |

Der Haken: **Das Modell liegt doppelt so oft falsch**, bei 23 statt 11 von 155 Feldern. Die Regeln lassen ein Feld lieber leer. Das Modell trägt eher etwas Falsches ein. Bei einer Rechnung ist das der schlimmere Fehler, denn ein leeres Feld fällt auf. Ein falscher Betrag nicht. Ohne Kontrolle würde ich keinem der beiden Verfahren Beträge überlassen. Eine einfache Kontrolle wäre zum Beispiel: Ergeben Netto und Steuer zusammen den Bruttobetrag?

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

Die Regeln sind stark, wenn ein Wert immer gleich aufgebaut ist, zum Beispiel bei der USt-IdNr. Das Modell ist stark, wenn die Beschriftung wechselt, zum Beispiel bei Namen und den meisten Summen.

Das Modell braucht 3,6 Sekunden pro Rechnung (Median auf einer RTX 3060 Ti, der Rechner war nebenbei ausgelastet). Die Regeln brauchen keine Grafikkarte.

Dazu kommen 54 Testdateien, die nur ein Ausdruck der XML-Felder sind. Dort schaffen die Regeln 94 % und das Modell 96 %. Klingt besser, sagt aber wenig aus: Diese Dateien sehen alle gleich aus. Die ehrlichen Zahlen sind 67 % und 79 %.

Alle Tabellen: [Regeln](ergebnisse/regeln.md) und [Modell](ergebnisse/qwen3.5-4b.md).

## Wie wird gemessen?

**Was zählt?** Zwölf Felder nach der Norm EN 16931, von der Rechnungsnummer bis zum Zahlbetrag. Die einzelnen Positionen fehlen noch. Ein Feld zählt nur, wenn es auch in der XML steht.

**Kann das Programm schummeln?** Nein. Es bekommt ein neu geschriebenes PDF, in dem nur die Seiten stecken. Ein Test durchsucht alle Datenströme nach Resten der XML.

**Wie streng ist der Vergleich?** Sehr streng. Nur Leerzeichen, Satzzeichen und Großschreibung sind egal. „Au bon moulin SARL“ statt „Au bon moulin“ zählt als falsch.

**Wie sind die Daten geteilt?** In Entwicklung und Test, getrennt nach Vorlage. Dieselbe Musterrechnung gibt es in der Sammlung in mehreren Versionen. Alle Versionen landen auf derselben Seite, darüber entscheidet ein Hash. Hat ein PDF denselben Text wie ein anderes, zählt es nur einmal.

**Was zählt nicht mit?** Zwei Dateien im Ordner `correct` tragen die XML einer fremden Rechnung. Sie sind aussortiert. Absichtlich fehlerhafte Dateien aus dem Ordner `fail` stehen in einer eigenen Tabelle.

Beide Verfahren waren fertig, bevor sie die Testrechnungen zum ersten Mal gesehen haben. Das lässt sich in den Commits nachprüfen: die Regeln in `cf7fae7`, die Anweisung für das Modell in `4103b9c`. Seitdem sind sie unverändert. Nachgebessert wurde nur die Spalte „Wert steht im PDF“.

## Was die Zahlen nicht sagen

- 14 Testrechnungen sind wenig. Ein einzelnes Feld verschiebt die Quote um 0,6 Prozentpunkte, eine ganze Vorlage um mehrere.
- Es sind Musterrechnungen, keine echten. Über Scans und Fotos sagt das Ergebnis nichts.
- Die Testdateien sind öffentlich. Vielleicht kennt das Modell einige davon aus dem Training. Ausschließen kann ich das nicht.
- Getestet ist ein Modell mit einer Anweisung. Andere Modelle können besser oder schlechter sein.
- Das Programm prüft nicht, ob eine E-Rechnung gültig ist. Dafür gibt es das Prüftool der KoSIT.

## Selbst ausprobieren

Du brauchst [uv](https://docs.astral.sh/uv/) und git. Die Testdaten kommen aus zwei öffentlichen Sammlungen:

```sh
mkdir -p daten
git clone --depth 1 https://github.com/ZUGFeRD/corpus daten/zugferd-corpus
git clone --depth 1 https://github.com/itplr-kosit/xrechnung-testsuite daten/xrechnung-testsuite

uv run e-rechnungs-leser bericht             # Messung der Regeln, wenige Sekunden
uv run e-rechnungs-leser lies rechnung.pdf   # eine Rechnung, PDF und XML nebeneinander
uv run pytest
```

Für das Modell muss zusätzlich [Ollama](https://ollama.com) laufen:

```sh
ollama pull qwen3.5:4b                       # 3,3 GB
uv run e-rechnungs-leser bericht --modell qwen3.5:4b
uv run e-rechnungs-leser lies rechnung.pdf --modell qwen3.5:4b
```

Die Antworten des Modells landen in `daten/antworten`. Bricht ein Lauf ab, geht es beim nächsten Mal dort weiter.

Meine Messung lief mit `ZUGFeRD/corpus` `02d4b56` und `xrechnung-testsuite` `1ce1daf` (beide Apache-2.0, nicht in diesem Repo enthalten), dazu `qwen3.5:4b` mit Ollama 0.40.25 und Temperatur 0.

## Aufbau

| Datei | Aufgabe |
|---|---|
| `korpus.py` | findet die PDFs, teilt sie in Entwicklung und Test |
| `wahrheit.py` | holt die XML aus dem PDF, liest CII und UBL |
| `sichtbar.py` | entfernt alle Anhänge, liest die Textebene |
| `regeln.py` | der Leser ohne KI |
| `modell.py` | der Leser mit lokalem Modell über Ollama |
| `messung.py`, `bericht.py` | Vergleich, Quoten, Tabelle |

Du willst ein anderes Verfahren testen? Es muss nur eine Funktion sein, die Text nimmt und die Felder aus `felder.py` zurückgibt.

Und woher weiß ich, dass die XML selbst richtig gelesen wird? E-Rechnungen gibt es in zwei XML-Formaten, CII und UBL. In der XRechnung-Testsuite liegen 40 Rechnungen in beiden Formaten. Bei 34 kommt dasselbe heraus. Die übrigen sechs unterscheiden sich schon im Original und sind im Test einzeln benannt.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
