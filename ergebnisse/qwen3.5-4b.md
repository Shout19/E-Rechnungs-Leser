# Trefferquote: qwen3.5:4b über Ollama

Rechenzeit des Modells je Rechnung: 3.6 Sekunden (Median).

126 PDFs ohne Fehlerabsicht, davon 3 nicht messbar. Nach Abzug textgleicher Dateien bleiben 114.

## Testdaten (beim Entwickeln nicht angesehen)

### Gestaltete Rechnungen

14 verschiedene Rechnungen aus 7 Vorlagen. Mittel je Vorlage: 83 %.

| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |
|---|--:|--:|--:|--:|--:|--:|
| Rechnungsnummer (BT-1) | 14 | 11 | 1 | 2 | 79 % | 86 % |
| Rechnungsdatum (BT-2) | 12 | 11 | 1 | 0 | 92 % | 92 % |
| Währung (BT-5) | 14 | 14 | 0 | 0 | 100 % | 100 % |
| Fälligkeit (BT-9) | 10 | 8 | 2 | 0 | 80 % | 90 % |
| Verkäufer (BT-27) | 14 | 13 | 1 | 0 | 93 % | 93 % |
| USt-IdNr. Verkäufer (BT-31) | 11 | 3 | 1 | 7 | 27 % | 100 % |
| Käufer (BT-44) | 14 | 11 | 3 | 0 | 79 % | 100 % |
| IBAN (BT-84) | 10 | 10 | 0 | 0 | 100 % | 100 % |
| Summe ohne USt. (BT-109) | 14 | 9 | 5 | 0 | 64 % | 86 % |
| USt.-Betrag (BT-110) | 14 | 13 | 1 | 0 | 93 % | 86 % |
| Summe mit USt. (BT-112) | 14 | 10 | 4 | 0 | 71 % | 93 % |
| Zahlbetrag (BT-115) | 14 | 10 | 4 | 0 | 71 % | 93 % |
| **Alle Felder** | 155 | 123 | 23 | 9 | 79 % | 93 % |

### Stylesheet-Ausdrucke der XML

54 verschiedene Rechnungen aus 14 Vorlagen. Mittel je Vorlage: 97 %.

| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |
|---|--:|--:|--:|--:|--:|--:|
| Rechnungsnummer (BT-1) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| Rechnungsdatum (BT-2) | 54 | 50 | 4 | 0 | 93 % | 100 % |
| Währung (BT-5) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| Fälligkeit (BT-9) | 13 | 11 | 1 | 1 | 85 % | 100 % |
| Verkäufer (BT-27) | 54 | 48 | 6 | 0 | 89 % | 100 % |
| USt-IdNr. Verkäufer (BT-31) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| Käufer (BT-44) | 54 | 49 | 5 | 0 | 91 % | 96 % |
| IBAN (BT-84) | 16 | 16 | 0 | 0 | 100 % | 100 % |
| Summe ohne USt. (BT-109) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| USt.-Betrag (BT-110) | 54 | 51 | 3 | 0 | 94 % | 100 % |
| Summe mit USt. (BT-112) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| Zahlbetrag (BT-115) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| **Alle Felder** | 569 | 549 | 19 | 1 | 96 % | 100 % |

## Entwicklungsdaten (daran ist das Verfahren gebaut, nur zum Vergleich)

### Gestaltete Rechnungen

9 verschiedene Rechnungen aus 5 Vorlagen. Mittel je Vorlage: 89 %.

| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |
|---|--:|--:|--:|--:|--:|--:|
| Rechnungsnummer (BT-1) | 9 | 8 | 0 | 1 | 89 % | 89 % |
| Rechnungsdatum (BT-2) | 9 | 8 | 1 | 0 | 89 % | 100 % |
| Währung (BT-5) | 9 | 9 | 0 | 0 | 100 % | 100 % |
| Fälligkeit (BT-9) | 6 | 5 | 1 | 0 | 83 % | 100 % |
| Verkäufer (BT-27) | 9 | 4 | 5 | 0 | 44 % | 100 % |
| USt-IdNr. Verkäufer (BT-31) | 7 | 6 | 0 | 1 | 86 % | 100 % |
| Käufer (BT-44) | 9 | 8 | 1 | 0 | 89 % | 100 % |
| IBAN (BT-84) | 6 | 3 | 3 | 0 | 50 % | 100 % |
| Summe ohne USt. (BT-109) | 9 | 9 | 0 | 0 | 100 % | 100 % |
| USt.-Betrag (BT-110) | 9 | 9 | 0 | 0 | 100 % | 89 % |
| Summe mit USt. (BT-112) | 9 | 9 | 0 | 0 | 100 % | 100 % |
| Zahlbetrag (BT-115) | 8 | 8 | 0 | 0 | 100 % | 100 % |
| **Alle Felder** | 99 | 86 | 11 | 2 | 87 % | 98 % |

### Stylesheet-Ausdrucke der XML

37 verschiedene Rechnungen aus 9 Vorlagen. Mittel je Vorlage: 98 %.

| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |
|---|--:|--:|--:|--:|--:|--:|
| Rechnungsnummer (BT-1) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| Rechnungsdatum (BT-2) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| Währung (BT-5) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| Fälligkeit (BT-9) | 13 | 12 | 1 | 0 | 92 % | 100 % |
| Verkäufer (BT-27) | 37 | 33 | 4 | 0 | 89 % | 100 % |
| USt-IdNr. Verkäufer (BT-31) | 35 | 35 | 0 | 0 | 100 % | 100 % |
| Käufer (BT-44) | 37 | 37 | 0 | 0 | 100 % | 97 % |
| IBAN (BT-84) | 12 | 11 | 1 | 0 | 92 % | 92 % |
| Summe ohne USt. (BT-109) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| USt.-Betrag (BT-110) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| Summe mit USt. (BT-112) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| Zahlbetrag (BT-115) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| **Alle Felder** | 393 | 387 | 6 | 0 | 98 % | 99 % |

## Nicht messbar

| Datei | Grund |
|---|---|
| `ZUGFeRDv1/correct/Konik/acme_invoice-42_ZUGFeRD.pdf` | XML gehört zu einer anderen Rechnung als das sichtbare PDF |
| `ZUGFeRDv2/correct/PHP_@gpFacturX/sample_inofficial_20190125_atgp_factur-x_v_1_0.pdf` | XML gehört zu einer anderen Rechnung als das sichtbare PDF |
| `unstructured/RE-E-974-Hetzner_2016-01-19_R0005532486.pdf` | keine XML eingebettet |

## Absichtlich fehlerhafte Dateien

Sie zählen in keiner Quote oben. „Abweichend“ heißt: Der Leser las etwas anderes, als in der XML steht.

| Datei | XML | richtig | abweichend | nicht gefunden |
|---|---|--:|--:|--:|
| `ZUGFeRDv1/fail/Mustangproject/fail1.pdf` | lesbar | 8 | 2 | 1 |
| `ZUGFeRDv1/fail/Mustangproject/fail2.pdf` | lesbar | 8 | 2 | 1 |
| `ZUGFeRDv1/fail/Mustangproject/fail3.pdf` | lesbar | 11 | 0 | 1 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Avoir_FR_type380_BASIC.pdf` | lesbar | 10 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Avoir_FR_type380_EN16931.pdf` | lesbar | 10 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Avoir_FR_type380_MINIMUM.pdf` | lesbar | 9 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Avoir_FR_type381_BASICWL.pdf` | lesbar | 10 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Avoir_FR_type381_EN16931.pdf` | lesbar | 10 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Avoir_FR_type381_MINIMUM.pdf` | lesbar | 9 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_DOM_BASIC.pdf` | lesbar | 10 | 2 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_DOM_EN16931.pdf` | lesbar | 10 | 2 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_FR_BASIC.pdf` | lesbar | 10 | 2 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_FR_EN16931.pdf` | lesbar | 10 | 2 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_UE_BASIC.pdf` | lesbar | 8 | 4 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_UE_EN16931.pdf` | lesbar | 8 | 4 | 0 |
| `ZUGFeRDv2/fail/FX-With-UBL-REC50304330.pdf` | lesbar | 8 | 2 | 1 |
| `ZUGFeRDv2/fail/MustangRE-20171118_506_ZUGFeRD1and2.pdf` | lesbar | 11 | 0 | 1 |
| `ZUGFeRDv2/fail/Mustangproject/MustangGnuaccountingBeispielRE-20171118_506.pdf` | lesbar | 11 | 0 | 1 |
| `ZUGFeRDv2/fail/Mustangproject/MustangGnuaccountingBeispielRE-20190610_507a.pdf` | lesbar | 7 | 4 | 1 |
| `ZUGFeRDv2/fail/Mustangproject/MustangGnuaccountingBeispielRE-20190610_507b.pdf` | lesbar | 7 | 4 | 1 |
| `ZUGFeRDv2/fail/Mustangproject/factur-x-invalid-xml-encoding-attribute.pdf` | XML nicht wohlgeformt: String not closed expecting " or ', line 1, column 38 | – | – | – |
| `ZUGFeRDv2/fail/Mustangproject/wrongFilename.pdf` | XML mit falschem Dateinamen: factur-y.xml | – | – | – |
| `ZUGFeRDv2/fail/ZUGFeRD_2.0_fully_compliant_complete.pdf` | lesbar | 4 | 5 | 2 |
| `ZUGFeRDv2/fail/ZUGFeRD_2_fully_compliant_complete.pdf` | lesbar | 4 | 5 | 3 |
| `ZUGFeRDv2/fail/python-factur-x/python-factur-x.pdf` | lesbar | 11 | 0 | 1 |
