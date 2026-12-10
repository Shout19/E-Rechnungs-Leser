"""Holt die eingebettete XML aus dem PDF und liest daraus die wahren Feldwerte (CII und UBL)."""

import io
import re
from datetime import date
from decimal import Decimal, InvalidOperation

import pypdf
from lxml import etree

from .felder import Wert

NAMEN = ("factur-x.xml", "zugferd-invoice.xml", "xrechnung.xml")  # Vergleich ohne Großschreibung
CII = ("CrossIndustryInvoice", "CrossIndustryDocument")
UBL = ("Invoice", "CreditNote")


class KeineWahrheit(Exception):
    """Das PDF liefert keine lesbare Rechnungs-XML. Der Text nennt den Grund."""


def xml_aus_pdf(pdf: bytes) -> tuple[str, bytes]:
    try:
        anhaenge = pypdf.PdfReader(io.BytesIO(pdf)).attachments
        gefunden = {name: inhalte[0] for name, inhalte in anhaenge.items() if name.lower().endswith(".xml")}
    except Exception as fehler:  # pypdf wirft bei kaputten Dateien sehr verschiedene Fehler
        raise KeineWahrheit(f"PDF nicht lesbar: {type(fehler).__name__}") from fehler
    for name, inhalt in gefunden.items():
        if name.lower() in NAMEN:
            return name, inhalt
    if gefunden:
        raise KeineWahrheit(f"XML mit falschem Dateinamen: {', '.join(gefunden)}")
    raise KeineWahrheit("keine XML eingebettet")


def _wurzel(xml: bytes) -> etree._Element:
    # Fremde Dateien: keine Entities auflösen, nichts nachladen.
    parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
    try:
        return etree.fromstring(xml, parser)
    except etree.XMLSyntaxError as fehler:
        raise KeineWahrheit(f"XML nicht wohlgeformt: {fehler.msg}") from fehler


def _knoten(element, pfad: str) -> list:
    """Pfad aus lokalen Namen ("A/B/C"), damit alle Namensraum-Versionen passen. "//" vorn sucht überall."""
    vorn = ".//" if pfad.startswith("//") else "./"
    schritte = "/".join(f"*[local-name()='{s}']" for s in pfad.lstrip("/").split("/"))
    return element.xpath(vorn + schritte)


def _texte(element, pfad: str) -> list[str]:
    return [t for k in _knoten(element, pfad) if (t := " ".join((k.text or "").split()))]


def _erster(element, pfad: str) -> str | None:
    return next(iter(_texte(element, pfad)), None)


def _betrag(text: str | None) -> Decimal | None:
    try:
        return Decimal(text) if text else None
    except InvalidOperation:
        return None


def _datum(text: str | None) -> date | None:
    teile = re.match(r"(\d{4})-?(\d\d)-?(\d\d)", text or "")
    try:
        return date(*map(int, teile.groups())) if teile else None
    except ValueError:
        return None


def _in_waehrung(knoten: list, waehrung: str | None) -> str | None:
    """Der Steuerbetrag kann zusätzlich in der Buchwährung dastehen. Gesucht ist der in Rechnungswährung."""
    passend = [k for k in knoten if k.get("currencyID") in (None, waehrung)] or knoten
    return passend[0].text.strip() if passend and passend[0].text else None


def _konten(abrechnung) -> list[str]:
    """BT-84 steht in CII in IBANID, erlaubt ist auch ProprietaryID. Dort zählt nur, was wie eine IBAN aussieht."""
    pfad = "SpecifiedTradeSettlementPaymentMeans/PayeePartyCreditorFinancialAccount/"
    eigene = [k for k in _texte(abrechnung, pfad + "ProprietaryID") if re.match(r"[A-Z]{2}\d\d", k)]
    return _texte(abrechnung, pfad + "IBANID") + eigene


def _cii(w) -> dict:
    def partei(rolle):
        return next(iter(_knoten(w, f"//{rolle}")), None)

    verkaeufer, kaeufer = partei("SellerTradeParty"), partei("BuyerTradeParty")
    abrechnung = next(
        iter(_knoten(w, "//ApplicableHeaderTradeSettlement") or _knoten(w, "//ApplicableSupplyChainTradeSettlement")),
        None,
    )
    if abrechnung is None:
        raise KeineWahrheit("CII ohne Abrechnungsteil")
    kopf = next(iter(_knoten(w, "ExchangedDocument") or _knoten(w, "HeaderExchangedDocument")), None)
    summen = next(
        iter(
            _knoten(abrechnung, "SpecifiedTradeSettlementHeaderMonetarySummation")
            or _knoten(abrechnung, "SpecifiedTradeSettlementMonetarySummation")
        ),
        None,
    )
    if kopf is None or summen is None:
        raise KeineWahrheit("CII ohne Kopf oder Summen")
    waehrung = _erster(abrechnung, "InvoiceCurrencyCode")
    ustid = None
    if verkaeufer is not None:
        ids = _knoten(verkaeufer, "SpecifiedTaxRegistration/ID")
        ustid = next((k.text for k in ids if k.get("schemeID") == "VA"), None)
    return {
        "rechnungsnummer": _erster(kopf, "ID"),
        "rechnungsdatum": _datum(_erster(kopf, "IssueDateTime/DateTimeString")),
        "waehrung": waehrung,
        "faelligkeit": _datum(_erster(abrechnung, "SpecifiedTradePaymentTerms/DueDateDateTime/DateTimeString")),
        "verkaeufer_name": _erster(verkaeufer, "Name") if verkaeufer is not None else None,
        "verkaeufer_ustid": ustid,
        "kaeufer_name": _erster(kaeufer, "Name") if kaeufer is not None else None,
        "iban": _konten(abrechnung),
        "netto": _betrag(_erster(summen, "TaxBasisTotalAmount")),
        "steuer": _betrag(_in_waehrung(_knoten(summen, "TaxTotalAmount"), waehrung)),
        "brutto": _betrag(_erster(summen, "GrandTotalAmount")),
        "zahlbetrag": _betrag(_erster(summen, "DuePayableAmount")),
    }


def _ubl(w) -> dict:
    waehrung = _erster(w, "DocumentCurrencyCode")
    summen = next(iter(_knoten(w, "LegalMonetaryTotal")), None)
    if summen is None:
        raise KeineWahrheit("UBL ohne Summen")

    def partei(rolle):
        pfad = f"{rolle}/Party/"
        return _erster(w, pfad + "PartyLegalEntity/RegistrationName") or _erster(w, pfad + "PartyName/Name")

    ustid = None
    for steuer in _knoten(w, "AccountingSupplierParty/Party/PartyTaxScheme"):
        if _erster(steuer, "TaxScheme/ID") == "VAT":
            ustid = _erster(steuer, "CompanyID")
    return {
        "rechnungsnummer": _erster(w, "ID"),
        "rechnungsdatum": _datum(_erster(w, "IssueDate")),
        "waehrung": waehrung,
        "faelligkeit": _datum(_erster(w, "DueDate") or _erster(w, "PaymentMeans/PaymentDueDate")),
        "verkaeufer_name": partei("AccountingSupplierParty"),
        "verkaeufer_ustid": ustid,
        "kaeufer_name": partei("AccountingCustomerParty"),
        "iban": _texte(w, "PaymentMeans/PayeeFinancialAccount/ID"),
        "netto": _betrag(_erster(summen, "TaxExclusiveAmount")),
        "steuer": _betrag(_in_waehrung(_knoten(w, "TaxTotal/TaxAmount"), waehrung)),
        "brutto": _betrag(_erster(summen, "TaxInclusiveAmount")),
        "zahlbetrag": _betrag(_erster(summen, "PayableAmount")),
    }


def _beide_vorzeichen(roh: dict, art: str | None) -> dict:
    """Gutschriften (Code 381) stehen in der XML positiv, auf dem Papier oft mit Minus. Beides gilt."""
    if art != "381":
        return roh
    return {f: [w, -w] if isinstance(w, Decimal) else w for f, w in roh.items()}


def lies_xml(xml: bytes) -> dict[str, list[Wert]]:
    """Feld -> zulässige Werte. Mehrere gibt es nur bei mehreren Konten. Fehlende Felder fehlen im Ergebnis."""
    wurzel = _wurzel(xml)
    art = etree.QName(wurzel).localname
    if art in CII or _knoten(wurzel, "HeaderExchangedDocument"):  # frühe ZUGFeRD-Entwürfe nennen die Wurzel "Invoice"
        roh = _cii(wurzel)
    elif art in UBL:
        roh = _ubl(wurzel)
    else:
        raise KeineWahrheit(f"unbekanntes XML-Format: {art}")
    listen = _beide_vorzeichen(roh, _erster(wurzel, "//TypeCode")) if art in CII else roh
    listen = {feld: wert if isinstance(wert, list) else [wert] for feld, wert in listen.items()}
    return {feld: werte for feld, werte in listen.items() if werte and werte[0] is not None}
