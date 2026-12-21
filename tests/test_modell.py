"""Tests des Modell-Lesers ohne Ollama: Der Server ist im Test nachgebaut."""

import json
import threading
from datetime import date
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from e_rechnungs_leser.felder import FELDER
from e_rechnungs_leser.modell import SCHEMA, Modell, felder_aus


def test_felder_werden_umgewandelt():
    antwort = {
        "rechnungsnummer": " T-1 ",
        "rechnungsdatum": "2026-02-03",
        "netto": 1150.10,
        "steuer": "218.50",
        "iban": None,
    }
    assert felder_aus(json.dumps(antwort)) == {
        "rechnungsnummer": "T-1",
        "rechnungsdatum": date(2026, 2, 3),
        "netto": Decimal("1150.10"),
        "steuer": Decimal("218.50"),
    }


@pytest.mark.parametrize("antwort", ["", "kein JSON", "[]", '{"netto": "viel"}', '{"rechnungsdatum": "3.2.26"}'])
def test_unlesbare_antwort_ergibt_nichts(antwort):
    assert felder_aus(antwort) == {}


@pytest.mark.parametrize("wert", ["NaN", "Infinity", "null", ""])
def test_keine_scheinzahlen(wert):
    assert felder_aus(json.dumps({"brutto": wert})) == {}


def test_schema_kennt_alle_felder():
    assert set(SCHEMA["properties"]) == set(SCHEMA["required"]) == set(FELDER)
    # Die Anweisung verlangt Zahlen. Erlaubt das Schema nur Text, antwortet das Modell mit null.
    assert SCHEMA["properties"]["netto"]["type"] == ["number", "null"]


def test_antwort_wird_nur_einmal_geholt(tmp_path):
    anfragen = []

    class Ollama(BaseHTTPRequestHandler):
        def do_POST(self):
            anfragen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            inhalt = {"message": {"content": '{"waehrung": "EUR"}'}, "prompt_eval_duration": 10**9, "eval_duration": 0}
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(inhalt).encode())

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Ollama)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        modell = Modell("probe", f"http://127.0.0.1:{server.server_port}", tmp_path)
        assert modell("Text") == modell("Text") == {"waehrung": "EUR"}
        assert modell.antwort("Text")["sekunden"] == 1
    finally:
        server.shutdown()
    assert len(anfragen) == 1
    assert anfragen[0]["messages"][1]["content"] == "Text"
    assert anfragen[0]["think"] is False
