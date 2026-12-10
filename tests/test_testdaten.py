"""Prüft die Wahrheit an den öffentlichen Testdaten. Ohne heruntergeladene Daten werden die Tests übersprungen."""

from pathlib import Path

import pytest

from e_rechnungs_leser.felder import normal
from e_rechnungs_leser.wahrheit import lies_xml

DATEN = Path(__file__).parent.parent / "daten"
SUITE = DATEN / "xrechnung-testsuite/src"
KORPUS = DATEN / "zugferd-corpus/XML-Rechnung"

# Hier unterscheiden sich die beiden Fassungen schon im Original (von Hand nachgesehen am 10.12.2026).
BEKANNT = {
    "01.21a-INVOICE_ubl.xml": {"verkaeufer_ustid"},  # verschiedene Nummern
    "01.01_comprehensive_test_ubl.xml": {"kaeufer_name"},  # Firmen- und Handelsname vertauscht
    "01.02_comprehensive_test_ubl.xml": {"kaeufer_name"},
    "01.03_comprehensive_test_ubl.xml": {"kaeufer_name"},
    "01.04_comprehensive_test_ubl.xml": {"kaeufer_name"},
    "01.05_minimal_test_ubl.xml": {"steuer"},  # fehlt in der CII-Fassung
}


def paare():
    for ubl in sorted(SUITE.rglob("*_ubl.xml")):
        cii = ubl.with_name(ubl.name.replace("_ubl", "_uncefact"))
        if cii.exists():
            yield pytest.param(ubl, cii, id=ubl.stem)


def werte(pfad):
    return {feld: {normal(feld, w) for w in liste} for feld, liste in lies_xml(pfad.read_bytes()).items()}


@pytest.mark.skipif(not SUITE.exists(), reason="XRechnung-Testsuite nicht heruntergeladen")
@pytest.mark.parametrize(("ubl", "cii"), list(paare()))
def test_ubl_und_cii_ergeben_dasselbe(ubl, cii):
    a, b = werte(ubl), werte(cii)
    verschieden = {f for f in a.keys() | b.keys() if a.get(f) != b.get(f)}
    assert verschieden == BEKANNT.get(ubl.name, set())


@pytest.mark.skipif(not SUITE.exists(), reason="XRechnung-Testsuite nicht heruntergeladen")
def test_jede_rechnung_der_testsuite_ist_lesbar():
    pflicht = {"rechnungsnummer", "rechnungsdatum", "waehrung", "verkaeufer_name", "netto", "brutto", "zahlbetrag"}
    dateien = list(SUITE.rglob("*.xml"))
    assert len(dateien) > 80
    for datei in dateien:
        assert pflicht <= lies_xml(datei.read_bytes()).keys(), datei.name
