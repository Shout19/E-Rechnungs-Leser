# Trefferquote: Regeln ohne KI

126 PDFs ohne Fehlerabsicht, davon 3 nicht messbar. Nach Abzug textgleicher Dateien bleiben 114.

## Testdaten (beim Schreiben der Regeln nicht angesehen)

### Gestaltete Rechnungen

14 verschiedene Rechnungen aus 7 Vorlagen. Mittel je Vorlage: 70 %.

| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |
|---|--:|--:|--:|--:|--:|--:|
| Rechnungsnummer (BT-1) | 14 | 12 | 0 | 2 | 86 % | 86 % |
| Rechnungsdatum (BT-2) | 12 | 11 | 1 | 0 | 92 % | 92 % |
| Währung (BT-5) | 14 | 14 | 0 | 0 | 100 % | 100 % |
| Fälligkeit (BT-9) | 10 | 4 | 1 | 5 | 40 % | 90 % |
| Verkäufer (BT-27) | 14 | 11 | 3 | 0 | 79 % | 93 % |
| USt-IdNr. Verkäufer (BT-31) | 11 | 10 | 1 | 0 | 91 % | 100 % |
| Käufer (BT-44) | 14 | 6 | 0 | 8 | 43 % | 100 % |
| IBAN (BT-84) | 10 | 10 | 0 | 0 | 100 % | 100 % |
| Summe ohne USt. (BT-109) | 14 | 11 | 1 | 2 | 79 % | 86 % |
| USt.-Betrag (BT-110) | 14 | 6 | 1 | 7 | 43 % | 86 % |
| Summe mit USt. (BT-112) | 14 | 5 | 1 | 8 | 36 % | 93 % |
| Zahlbetrag (BT-115) | 14 | 4 | 2 | 8 | 29 % | 93 % |
| **Alle Felder** | 155 | 104 | 11 | 40 | 67 % | 93 % |

### Stylesheet-Ausdrucke der XML

54 verschiedene Rechnungen aus 14 Vorlagen. Mittel je Vorlage: 94 %.

| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |
|---|--:|--:|--:|--:|--:|--:|
| Rechnungsnummer (BT-1) | 54 | 47 | 7 | 0 | 87 % | 100 % |
| Rechnungsdatum (BT-2) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| Währung (BT-5) | 54 | 53 | 1 | 0 | 98 % | 100 % |
| Fälligkeit (BT-9) | 13 | 11 | 0 | 2 | 85 % | 100 % |
| Verkäufer (BT-27) | 54 | 46 | 8 | 0 | 85 % | 100 % |
| USt-IdNr. Verkäufer (BT-31) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| Käufer (BT-44) | 54 | 50 | 4 | 0 | 93 % | 96 % |
| IBAN (BT-84) | 16 | 5 | 0 | 11 | 31 % | 100 % |
| Summe ohne USt. (BT-109) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| USt.-Betrag (BT-110) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| Summe mit USt. (BT-112) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| Zahlbetrag (BT-115) | 54 | 54 | 0 | 0 | 100 % | 100 % |
| **Alle Felder** | 569 | 536 | 20 | 13 | 94 % | 100 % |

## Entwicklungsdaten (daran sind die Regeln gebaut, nur zum Vergleich)

### Gestaltete Rechnungen

9 verschiedene Rechnungen aus 5 Vorlagen. Mittel je Vorlage: 74 %.

| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |
|---|--:|--:|--:|--:|--:|--:|
| Rechnungsnummer (BT-1) | 9 | 8 | 0 | 1 | 89 % | 89 % |
| Rechnungsdatum (BT-2) | 9 | 9 | 0 | 0 | 100 % | 100 % |
| Währung (BT-5) | 9 | 9 | 0 | 0 | 100 % | 100 % |
| Fälligkeit (BT-9) | 6 | 5 | 0 | 1 | 83 % | 100 % |
| Verkäufer (BT-27) | 9 | 3 | 6 | 0 | 33 % | 100 % |
| USt-IdNr. Verkäufer (BT-31) | 7 | 7 | 0 | 0 | 100 % | 100 % |
| Käufer (BT-44) | 9 | 9 | 0 | 0 | 100 % | 100 % |
| IBAN (BT-84) | 6 | 6 | 0 | 0 | 100 % | 100 % |
| Summe ohne USt. (BT-109) | 9 | 7 | 0 | 2 | 78 % | 100 % |
| USt.-Betrag (BT-110) | 9 | 7 | 0 | 2 | 78 % | 89 % |
| Summe mit USt. (BT-112) | 9 | 7 | 0 | 2 | 78 % | 100 % |
| Zahlbetrag (BT-115) | 8 | 6 | 0 | 2 | 75 % | 100 % |
| **Alle Felder** | 99 | 83 | 6 | 10 | 84 % | 98 % |

### Stylesheet-Ausdrucke der XML

37 verschiedene Rechnungen aus 9 Vorlagen. Mittel je Vorlage: 98 %.

| Feld | in der XML | richtig | falsch | nicht gefunden | Trefferquote | Wert steht im PDF |
|---|--:|--:|--:|--:|--:|--:|
| Rechnungsnummer (BT-1) | 37 | 36 | 0 | 1 | 97 % | 100 % |
| Rechnungsdatum (BT-2) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| Währung (BT-5) | 37 | 36 | 0 | 1 | 97 % | 100 % |
| Fälligkeit (BT-9) | 13 | 12 | 1 | 0 | 92 % | 100 % |
| Verkäufer (BT-27) | 37 | 34 | 3 | 0 | 92 % | 100 % |
| USt-IdNr. Verkäufer (BT-31) | 35 | 35 | 0 | 0 | 100 % | 100 % |
| Käufer (BT-44) | 37 | 36 | 1 | 0 | 97 % | 97 % |
| IBAN (BT-84) | 12 | 10 | 1 | 1 | 83 % | 92 % |
| Summe ohne USt. (BT-109) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| USt.-Betrag (BT-110) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| Summe mit USt. (BT-112) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| Zahlbetrag (BT-115) | 37 | 37 | 0 | 0 | 100 % | 100 % |
| **Alle Felder** | 393 | 384 | 6 | 3 | 98 % | 99 % |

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
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_DOM_BASIC.pdf` | lesbar | 11 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_DOM_EN16931.pdf` | lesbar | 11 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_FR_BASIC.pdf` | lesbar | 11 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_FR_EN16931.pdf` | lesbar | 11 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_UE_BASIC.pdf` | lesbar | 11 | 1 | 0 |
| `ZUGFeRDv2/fail/FNFE-factur-x-examples/Facture_UE_EN16931.pdf` | lesbar | 11 | 1 | 0 |
| `ZUGFeRDv2/fail/FX-With-UBL-REC50304330.pdf` | lesbar | 5 | 2 | 4 |
| `ZUGFeRDv2/fail/MustangRE-20171118_506_ZUGFeRD1and2.pdf` | lesbar | 11 | 0 | 1 |
| `ZUGFeRDv2/fail/Mustangproject/MustangGnuaccountingBeispielRE-20171118_506.pdf` | lesbar | 11 | 0 | 1 |
| `ZUGFeRDv2/fail/Mustangproject/MustangGnuaccountingBeispielRE-20190610_507a.pdf` | lesbar | 7 | 0 | 5 |
| `ZUGFeRDv2/fail/Mustangproject/MustangGnuaccountingBeispielRE-20190610_507b.pdf` | lesbar | 7 | 0 | 5 |
| `ZUGFeRDv2/fail/Mustangproject/factur-x-invalid-xml-encoding-attribute.pdf` | XML nicht wohlgeformt: String not closed expecting " or ', line 1, column 38 | – | – | – |
| `ZUGFeRDv2/fail/Mustangproject/wrongFilename.pdf` | XML mit falschem Dateinamen: factur-y.xml | – | – | – |
| `ZUGFeRDv2/fail/ZUGFeRD_2.0_fully_compliant_complete.pdf` | lesbar | 2 | 3 | 6 |
| `ZUGFeRDv2/fail/ZUGFeRD_2_fully_compliant_complete.pdf` | lesbar | 3 | 3 | 6 |
| `ZUGFeRDv2/fail/python-factur-x/python-factur-x.pdf` | lesbar | 11 | 0 | 1 |
