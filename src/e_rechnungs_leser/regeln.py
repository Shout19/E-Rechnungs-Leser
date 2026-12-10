"""Vergleichsverfahren ohne KI: liest Felder mit Suchwörtern und Mustern aus der Textebene.

Die Regeln sind nur an den Vorlagen der Seite "entwicklung" gebaut (siehe korpus.py). Ein Feld, das keine
Regel findet, fehlt im Ergebnis. Geraten wird nicht.
"""

import re
from datetime import date
from decimal import Decimal

from .felder import Wert

_MONATE = {
    name: nummer
    for nummer, namen in enumerate(
        [
            ("januar", "january", "janvier"),
            ("februar", "february", "février"),
            ("märz", "march", "mars"),
            ("april", "avril"),
            ("mai", "may"),
            ("juni", "june", "juin"),
            ("juli", "july", "juillet"),
            ("august", "août"),
            ("september", "septembre"),
            ("oktober", "october", "octobre"),
            ("november", "novembre"),
            ("dezember", "december", "décembre"),
        ],
        start=1,
    )
    for name in namen
}
_DATUM = re.compile(
    r"(?<!\d)(?:(?P<iso>\d{4}-\d\d-\d\d)|(?P<t>\d{1,2})\.\s?(?P<m>\d{1,2})\.\s?(?P<j>\d{4}|\d\d)"
    r"|(?P<a>\d{1,2})/(?P<b>\d{1,2})/(?P<j2>\d{4})"
    r"|(?P<t2>\d{1,2})\.?\s?(?P<name>[A-Za-zäéû]{3,9})\s?(?P<j3>\d{4}))(?!\d)"
)
# Ein Betrag hat zwei bis vier Nachkommastellen. So fallen Mengen, Prozente und Hausnummern weg.
_BETRAG = re.compile(r"(?<![\d.,])-?\s?(?:\d{1,3}(?:[., ]\d{3})+|\d+)[.,]\d{2,4}(?![\d.,]*\d)(?!\s?%)")
_IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){2,7}(?:\s?\d{1,3})?(?![A-Za-z0-9])")
_IBAN_LAENGE = {"DE": 22, "FR": 27, "AT": 20, "CH": 21, "NL": 18, "BE": 16, "ES": 24, "IT": 27, "LU": 20}
_USTID = r"(?:DE\s?\d{9}|FR\s?[A-Z0-9]{2}\s?\d{9}|ATU\d{8}|ES[A-Z0-9]\d{7}[A-Z0-9]|NL\d{9}B\d\d|[A-Z]{2}\d{8,12})"
_ANREDE = r"Herrn?|Frau"
_RECHTSFORM = re.compile(r"\b(?:GmbH|AG|SARL|SAS|KG|OHG|UG|e\.\s?V\.|a\.\s?G\.|eG|Ltd|S\.?A\.?)(?![\w])", re.I)


def _datum(text: str, monat_zuerst: bool = False) -> date | None:
    t = _DATUM.search(text)
    if not t:
        return None
    try:
        if t["iso"]:
            return date.fromisoformat(t["iso"])
        if t["t"]:
            jahr = int(t["j"])
            return date(jahr + 2000 if jahr < 100 else jahr, int(t["m"]), int(t["t"]))
        if t["a"]:
            tag, monat = (t["b"], t["a"]) if monat_zuerst else (t["a"], t["b"])
            return date(int(t["j2"]), int(monat), int(tag))
        monat = _MONATE.get(t["name"].lower())
        return date(int(t["j3"]), monat, int(t["t2"])) if monat else None
    except ValueError:
        return None


def _zahl(text: str) -> Decimal:
    """Das letzte Trennzeichen ist das Dezimalzeichen: 1.980,00 und 1,980.00 sind derselbe Betrag."""
    roh = re.sub(r"\s", "", text)
    ganz, _, rest = roh.replace(",", ".").rpartition(".")
    return Decimal(f"{ganz.replace('.', '')}.{rest}")


def _betraege(zeile: str) -> list[Decimal]:
    return [_zahl(t.group()) for t in _BETRAG.finditer(zeile)]


def _nach(zeilen: list[str], suchwort: str) -> list[str]:
    """Reste aller Zeilen hinter dem Suchwort."""
    muster = re.compile(suchwort, re.I)
    return [z[t.end() :] for z in zeilen if (t := muster.search(z))]


def _betrag_zu(zeilen: list[str], *suchwoerter: str) -> Decimal | None:
    """Erstes passendes Suchwort gewinnt, die Reihenfolge geht vom eindeutigen zum mehrdeutigen."""
    for wort in suchwoerter:
        for rest in _nach(zeilen, wort):
            if werte := _betraege(rest):
                return werte[-1]
    return None


def _rechnungsnummer(zeilen: list[str]) -> str | None:
    nummer = r"\s*[:#]?\s*(?P<n>(?=[\w./-]*\d)[\w][\w./-]*)"
    for muster in (
        r"(?:Rechnungs?|Beleg|Gutschrifts?|Invoice)\s?-?\s?(?:nummer|Nr\.?|number|no\.?)" + nummer,
        r"(?:rechnung|gutschrift|korrektur)\b[^\t]{0,25}?(?:Nr\.?|#)" + nummer,
        r"^(?:Facture|Avoir|Invoice|Credit note|Rechnung)" + nummer,
    ):
        for zeile in zeilen:
            if t := re.search(muster, zeile, re.I):
                return t["n"].rstrip(".")
    return None


def _rechnungsdatum(zeilen: list[str], monat_zuerst: bool) -> date | None:
    for rest in _nach(zeilen, r"(?:Rechnungs|Beleg)-?\s?datum|Date de facture|Invoice Date"):
        if d := _datum(rest, monat_zuerst):
            return d
    # "Rechnung Nr. 5 vom 01.02.2020", auch umbrochen. Nicht: "Rechnung gemäß Bestellung vom ..."
    satz = r"(?:rechnung|gutschrift|korrektur)\b(?:(?!bestell|liefer).){0,60}?\bv[ou][mn]\s+(?=\d)"
    for t in re.finditer(satz, " ".join(zeilen), re.I):
        if d := _datum(" ".join(zeilen)[t.end() : t.end() + 20], monat_zuerst):
            return d
    for rest in _nach(zeilen, r"^Datum\b"):
        if d := _datum(rest, monat_zuerst):
            return d
    # Briefkopf: eine Zeile, die nur aus einem Datum besteht oder auf eines endet
    for zeile in zeilen[:25]:
        if (t := _DATUM.search(zeile)) and t.end() == len(zeile.rstrip()) and "bis" not in zeile:
            return _datum(zeile, monat_zuerst)
    return None


def _faelligkeit(zeilen: list[str], monat_zuerst: bool) -> date | None:
    for rest in _nach(zeilen, r"Date d.échéance|Due Date|Fälligkeits?-?(?:datum|termin)|fällig (?:am|bis)"):
        if d := _datum(rest, monat_zuerst):
            return d
    satz = r"(?:zahlbar|überweisen|zu zahlen|begleichen).{0,60}?\bbis (?:zum )?(?=\d)"
    if t := re.search(satz, " ".join(zeilen), re.I):
        if d := _datum(" ".join(zeilen)[t.end() : t.end() + 20], monat_zuerst):
            return d
    for i, zeile in enumerate(zeilen):  # Tabelle "Beschreibung Fälligkeit Teilzahlung"
        if re.search(r"Beschreibung\s?Fälligkeit", zeile) and i + 1 < len(zeilen):
            t = _DATUM.search(zeilen[i + 1])
            if t and t.end() == len(zeilen[i + 1].rstrip()):
                return _datum(t.group())
    return None


def _iban(text: str) -> str | None:
    for t in _IBAN.finditer(text):
        roh = re.sub(r"\s", "", t.group())
        laenge = _IBAN_LAENGE.get(roh[:2])
        if laenge and len(roh) >= laenge:
            return roh[:laenge]
    return None


def _name_in_block(zeilen: list[str], kopf: str) -> str | None:
    """Name nach einer Überschrift wie "Verkäufer:". Nummern und Kennungen dazwischen werden übersprungen."""
    for i, zeile in enumerate(zeilen):
        if not re.match(kopf, zeile, re.I):
            continue
        for j in range(i + 1, min(i + 6, len(zeilen))):
            if t := re.match(r"Name\s?:\s?(.+)", zeilen[j]):
                return t[1].strip()
            kandidat = zeilen[j].split("\t")[0]
            if re.match(r"[^\t]*\t?\s?:", zeilen[j]) or re.match(r"GLN\b", kandidat):
                continue
            return _mit_anrede(zeilen, j)
    return None


def _mit_anrede(zeilen: list[str], i: int) -> str:
    """Erste Spalte der Zeile. Steht dort nur die Anrede, gehört die nächste Zeile dazu."""
    name = zeilen[i].split("\t")[0].strip()
    if re.fullmatch(_ANREDE, name) and i + 1 < len(zeilen):
        name += " " + zeilen[i + 1].split("\t")[0].strip()
    return name


def _ohne_anschrift(zeile: str) -> str:
    """Absenderzeile "Firma GmbH - Straße 1 - Ort" oder "Firma ● Straße": nur der erste Teil ist der Name."""
    return re.split(r"\t|\s[-–●•|·]\s|\s?[●•|·]\s?", zeile)[0].strip()


def _verkaeufer(zeilen: list[str]) -> str | None:
    if name := _name_in_block(zeilen, r"(?:Verkäufer|Rechnungsersteller|Lieferant|Seller)\s?:?(?:\t|$)"):
        return name
    for zeile in zeilen[:12]:
        if _RECHTSFORM.search(teil := _ohne_anschrift(zeile)):
            return teil
    return None


def _kaeufer(zeilen: list[str]) -> str | None:
    kopf = r"(?:Käufer(?:\s?/\s?Leistungsempfänger)?|Rechnungsempfänger|Kunde|Buyer)\s?:?(?:\t|$)"
    if name := _name_in_block(zeilen, kopf):
        return name
    for i, zeile in enumerate(zeilen[:-1]):
        if re.match(r"Adresse de livraison|Delivery Address", zeile):
            return zeilen[i + 1].split("\t")[0].strip()
        if re.fullmatch(_ANREDE, zeile.split("\t")[0]):
            return _mit_anrede(zeilen, i)
    return None


def _glaetten(text: str) -> str:
    """Manche PDFs setzen nach der ersten Ziffer eine Lücke: "Nr. 4 71102 vom 0 5.03.2018"."""
    text = re.sub(r"\b(\d) (?=\d\.\d\d\.\d{4})", r"\1", text)
    return re.sub(r"(\bNr\. ?\d) (?=\d{3})", r"\1", text)


def lies_text(text: str) -> dict[str, Wert]:
    text = _glaetten(text)
    zeilen = [z.strip() for z in text.splitlines() if z.strip()]
    # Schrägstrich-Daten: US-Reihenfolge nur, wenn die Rechnung englisch beschriftet ist.
    monat_zuerst = bool(re.search(r"Invoice Date|Due Date", text))

    brutto = _betrag_zu(
        zeilen,
        r"Bruttosumme",
        r"Rechnungssumme\s?Brutto|Total TTC|Gesamtsumme\s?brutto",
        r"Rechnungsbetrag|Gesamtbetrag\s?:|Rechnungssumme\s?:|Endbetrag",
        r"^Total\b",
    )
    netto = _betrag_zu(
        zeilen,
        r"Rechnungssumme\s?ohne\s?USt",
        r"Rechnungssumme\s?Netto|Total HT|Net total|Nettobetrag\s?:|Nettosumme|Summe\s?netto",
        r"Gesamtbeitrag|Zwischensumme",
    )
    steuer = _betrag_zu(
        zeilen,
        r"^Steuerbetrag",
        r"Total taxes|Tax Total|USt\.?\s?Gesamt|Umsatzsteuer\s?gesamt|Summe\s?USt",
        r"^Versicherungs?steuer",
    )
    if steuer is None and netto is not None and brutto is not None:
        steuer = brutto - netto
    ergebnis = {
        "rechnungsnummer": _rechnungsnummer(zeilen),
        "rechnungsdatum": _rechnungsdatum(zeilen, monat_zuerst),
        "faelligkeit": _faelligkeit(zeilen, monat_zuerst),
        "verkaeufer_name": _verkaeufer(zeilen),
        "kaeufer_name": _kaeufer(zeilen),
        "iban": _iban(text),
        "netto": netto,
        "steuer": steuer,
        "brutto": brutto,
        "zahlbetrag": _betrag_zu(zeilen, r"Zahlbetrag", r"Solde à payer|Residual|noch zu zahlen|Restbetrag"),
    }
    if ergebnis["zahlbetrag"] is None:
        ergebnis["zahlbetrag"] = brutto
    if t := re.search(r"(?:Währung|Beträge\s?in|Currency)\s*:?\s*([A-Z]{3})\b", text):
        ergebnis["waehrung"] = t[1]
    elif "€" in text or re.search(r"\bEUR\b", text):
        ergebnis["waehrung"] = "EUR"
    if t := re.search(r"(?:USt|UID|TVA|VAT)[^\n:]{0,20}:?\s?(" + _USTID + r")\b", text):
        ergebnis["verkaeufer_ustid"] = t[1]
    return {feld: wert for feld, wert in ergebnis.items() if wert is not None}
