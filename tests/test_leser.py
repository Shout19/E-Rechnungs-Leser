"""Tests ohne fremde Daten: erfundene Rechnungen, im Test selbst gebaut."""

import io
from datetime import date
from decimal import Decimal

import pypdf
import pytest
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from e_rechnungs_leser.felder import normal
from e_rechnungs_leser.korpus import darstellung_von, seite_von, vorlage_von
from e_rechnungs_leser.messung import gehoert_zusammen, steht_im_text, vergleiche
from e_rechnungs_leser.regeln import _datum, _zahl, lies_text
from e_rechnungs_leser.sichtbar import ohne_anhaenge, textebene
from e_rechnungs_leser.wahrheit import KeineWahrheit, lies_xml, xml_aus_pdf

TEXT = """Testbetrieb GmbH - Musterweg 1 - 12345 Musterort
Herrn
Max Beispiel
Rechnung Nr. T-2026/17 vom 03.02.2026
Arbeitszeit 3 Std 50,00 150,00
Nettosumme 1.150,00
Umsatzsteuer gesamt 218,50
Rechnungsbetrag 1.368,50 EUR
Zahlbar ohne Abzug bis zum 17.02.2026
IBAN DE02 1203 0000 0000 2020 51 USt-IdNr. DE123456789"""

CII = """<?xml version="1.0" encoding="UTF-8"?>
<r:CrossIndustryInvoice xmlns:r="urn:r" xmlns:a="urn:a">
<r:ExchangedDocument><a:ID>T-2026/17</a:ID><a:TypeCode>{art}</a:TypeCode>
<a:IssueDateTime><a:DateTimeString format="102">20260203</a:DateTimeString></a:IssueDateTime></r:ExchangedDocument>
<r:SupplyChainTradeTransaction><a:ApplicableHeaderTradeAgreement>
<a:SellerTradeParty><a:Name>Testbetrieb GmbH</a:Name>
<a:SpecifiedTaxRegistration><a:ID schemeID="FC">12/345</a:ID></a:SpecifiedTaxRegistration>
<a:SpecifiedTaxRegistration><a:ID schemeID="VA">DE123456789</a:ID></a:SpecifiedTaxRegistration></a:SellerTradeParty>
<a:BuyerTradeParty><a:Name>Herrn Max Beispiel</a:Name></a:BuyerTradeParty></a:ApplicableHeaderTradeAgreement>
<a:ApplicableHeaderTradeSettlement><a:InvoiceCurrencyCode>EUR</a:InvoiceCurrencyCode>
<a:SpecifiedTradeSettlementHeaderMonetarySummation><a:TaxBasisTotalAmount>1150.00</a:TaxBasisTotalAmount>
<a:TaxTotalAmount currencyID="USD">250.00</a:TaxTotalAmount><a:TaxTotalAmount currencyID="EUR">218.50</a:TaxTotalAmount>
<a:GrandTotalAmount>1368.50</a:GrandTotalAmount><a:DuePayableAmount>1368.50</a:DuePayableAmount>
</a:SpecifiedTradeSettlementHeaderMonetarySummation></a:ApplicableHeaderTradeSettlement>
</r:SupplyChainTradeTransaction></r:CrossIndustryInvoice>"""


def pdf_mit(text: str, anhaenge: dict[str, bytes]) -> bytes:
    schreiber = pypdf.PdfWriter()
    seite = schreiber.add_blank_page(595, 842)
    schrift = {"/Type": "/Font", "/Subtype": "/Type1", "/BaseFont": "/Helvetica", "/Encoding": "/WinAnsiEncoding"}
    schrift = DictionaryObject({NameObject(k): NameObject(v) for k, v in schrift.items()})
    seite[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): schrift})}
    )
    inhalt = DecodedStreamObject()
    zeilen = " ".join(f"({z}) Tj T*" for z in text.splitlines())
    inhalt.set_data(f"BT /F1 10 Tf 14 TL 50 780 Td {zeilen} ET".encode("cp1252"))
    seite[NameObject("/Contents")] = schreiber._add_object(inhalt)
    for name, daten in anhaenge.items():
        schreiber.add_attachment(name, daten)
    ziel = io.BytesIO()
    schreiber.write(ziel)
    return ziel.getvalue()


def test_ganzer_weg_von_pdf_bis_urteil():
    pdf = pdf_mit(TEXT, {"factur-x.xml": CII.format(art=380).encode()})
    wahr = lies_xml(xml_aus_pdf(pdf)[1])
    urteile = vergleiche(lies_text(textebene(ohne_anhaenge(pdf))), wahr)
    assert len(urteile) == 10
    assert set(urteile.values()) == {"richtig"}


def test_leser_bekommt_die_xml_nicht_zu_sehen():
    pdf = pdf_mit(TEXT, {"factur-x.xml": b"<GEHEIM/>" * 50})
    sauber = pypdf.PdfReader(io.BytesIO(ohne_anhaenge(pdf)))
    assert not sauber.attachments
    for nummer in range(1, len(sauber.xref[0]) + 1):
        objekt = sauber.get_object(nummer)
        if hasattr(objekt, "get_data"):
            assert b"GEHEIM" not in objekt.get_data()


def test_steuer_in_rechnungswaehrung():
    assert lies_xml(CII.format(art=380).encode())["steuer"] == [Decimal("218.50")]


def test_gutschrift_gilt_mit_beiden_vorzeichen():
    assert lies_xml(CII.format(art=381).encode())["brutto"] == [Decimal("1368.50"), Decimal("-1368.50")]


@pytest.mark.parametrize(
    ("anhaenge", "grund"),
    [
        ({}, "keine XML"),
        ({"factur-y.xml": b"<a/>"}, "falschem Dateinamen"),
        ({"factur-x.xml": b"<a"}, "nicht wohlgeformt"),
        ({"factur-x.xml": b"<a/>"}, "unbekanntes XML-Format"),
    ],
)
def test_fehlerhafte_dateien_nennen_den_grund(anhaenge, grund):
    with pytest.raises(KeineWahrheit, match=grund):
        lies_xml(xml_aus_pdf(pdf_mit(TEXT, anhaenge))[1])


def test_xml_laedt_keine_fremden_dateien(tmp_path):
    (tmp_path / "geheim").write_text("GEHEIM")
    doctype = f'<!DOCTYPE x [<!ENTITY g SYSTEM "file://{tmp_path}/geheim">]>'
    xml = CII.format(art=380).replace("?>\n", "?>\n" + doctype, 1).replace("T-2026/17", "&g;")
    assert "GEHEIM" not in str(lies_xml(xml.encode()))


@pytest.mark.parametrize(
    ("text", "wert"),
    [
        ("1.980,00", "1980.00"),
        ("1,980.00", "1980.00"),
        ("9,9000", "9.9000"),
        ("120 000,00", "120000.00"),
        ("-4,10", "-4.10"),
    ],
)
def test_zahlen(text, wert):
    assert _zahl(text) == Decimal(wert)


@pytest.mark.parametrize(
    ("text", "us", "wert"),
    [
        ("5.3.2018", False, date(2018, 3, 5)),
        ("18. April 2014", False, date(2014, 4, 18)),
        ("2019-01-25", False, date(2019, 1, 25)),
        ("11/03/2017", False, date(2017, 3, 11)),
        ("11/03/2017", True, date(2017, 11, 3)),
        ("31.02.2018", False, None),
    ],
)
def test_datum(text, us, wert):
    assert _datum(text, us) == wert


def test_vergleich_ist_streng_aber_nicht_pingelig():
    assert normal("verkaeufer_name", "Muster GmbH") == normal("verkaeufer_name", "MUSTER  GMBH")
    assert normal("verkaeufer_name", "Muster GmbH") != normal("verkaeufer_name", "Muster")
    assert normal("iban", "DE02 1203") == normal("iban", "DE021203")
    urteile = vergleiche({"netto": Decimal("1")}, {"netto": [Decimal("2")], "brutto": [Decimal("3")]})
    assert urteile == {"netto": "falsch", "brutto": "fehlt"}


def test_vertauschte_xml_wird_erkannt():
    wahr = lies_xml(CII.format(art=380).encode())
    assert gehoert_zusammen(wahr, TEXT)
    assert not gehoert_zusammen(wahr, "Rechnung Nr. 99 Summe 12,00")


def test_sichtbarkeit():
    assert steht_im_text("brutto", Decimal("1368.5"), TEXT)
    assert not steht_im_text("brutto", Decimal("368.5"), TEXT)
    assert steht_im_text("rechnungsdatum", date(2026, 2, 3), TEXT)
    assert not steht_im_text("rechnungsdatum", date(2026, 2, 7), TEXT)
    assert steht_im_text("rechnungsdatum", date(2014, 4, 18), "Nr: 00.7 18. April 2014")
    assert not steht_im_text("rechnungsdatum", date(2014, 4, 8), "18. April 2014")


def test_varianten_einer_rechnung_bleiben_auf_einer_seite():
    namen = [
        "ZUGFeRDv1/correct/Intarsys/ZUGFeRD_1p0_BASIC_Einfach.pdf",
        "ZUGFeRDv2/correct/intarsys/EN16931/zugferd_2p0_EN16931_Einfach.pdf",
        "XML-Rechnung/FX/XRECHNUNG_Einfach.pdf",
    ]
    assert {vorlage_von(n) for n in namen} == {"awv-einfach"}
    assert len({seite_von(vorlage_von(n)) for n in namen}) == 1
    assert [darstellung_von(n) for n in namen] == ["gestaltet", "stylesheet", "stylesheet"]
