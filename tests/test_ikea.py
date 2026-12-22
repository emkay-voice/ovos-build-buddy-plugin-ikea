"""IKEA's search, product page and PDF text, as recorded in tests/data – no network."""
import json
from pathlib import Path

import pytest

from ovos_build_buddy_plugin_ikea import IkeaSource, instructions_in, item_number, market, warnings_in

DATA = Path(__file__).resolve().parent / "data"
TEXT = (DATA / "billy-text.txt").read_text(encoding="utf-8")


class Answer:
    def __init__(self, path):
        self.path = path

    def raise_for_status(self):
        pass

    def json(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    @property
    def text(self):
        return self.path.read_text(encoding="utf-8")


class Web:
    def __init__(self):
        self.asked = []

    def __call__(self, url, timeout=None, headers=None, params=None):
        self.asked.append((url, params))
        return Answer(DATA / ("search-billy.json" if "search" in url else "page-billy.html"))


@pytest.fixture
def ikea():
    return IkeaSource(get=Web())


def test_markets():
    assert market("da-DK") == "dk/da" and market("pt-BR") == "pt/pt" and market("eu-ES") == "es/eu"
    assert market("da") == "dk/da" and market("xx-XX") == "us/en"


def test_item_numbers():
    assert item_number("002.638.50") == "00263850"
    assert item_number("article 002 638 50") == "00263850"
    assert item_number("set 10266") is None


def test_find_by_name(ikea):
    hits = ikea.find("billy", "da-DK")
    assert [h["id"] for h in hits] == ["00263850", "50263838", "90401932"]
    assert hits[0]["name"] == "BILLY Reol, 80x28x202 cm" and hits[0]["image"].startswith("https://")
    assert ikea._get.asked[0][0].endswith("/dk/da/search-result-page")


def test_find_by_number(ikea):
    assert [h["id"] for h in ikea.find("002.638.50", "da-DK")] == ["00263850"]


def test_lego_numbers_are_not_ikea(ikea):
    assert ikea.find("set 10266", "da-DK") == [] and ikea._get.asked == []


def test_instructions(ikea):
    ikea.find("billy", "da-DK")
    assert ikea.instructions("00263850", "da-DK") == [
        {"url": "https://www.ikea.com/dk/da/assembly_instructions/billy-reol-hvid__AA-1823127-9-2.pdf",
         "title": "BILLY Reol"}]


def test_instructions_without_search_first(ikea):
    assert len(ikea.instructions("00263850", "da-DK")) == 1


def test_instructions_fallback_to_links():
    html = '<a href="https://www.ikea.com/dk/da/assembly_instructions/malm__AA-1.pdf">x</a>'
    assert instructions_in(html, page="https://www.ikea.com/dk/da/p/malm-kommode-1/") == [{"url": "https://www.ikea.com/dk/da/assembly_instructions/malm__AA-1.pdf", "title": ""}]


@pytest.mark.parametrize("lang,start", [
    ("da-DK", "Der kan opstå"), ("en-US", "Serious or fatal"), ("de-DE", "Wenn Möbelstücke"),
    ("fr-FR", "Risque de blessure"), ("nl-NL", "Wanneer meubels"), ("nb-NO", "Alvorlige og"),
    ("sv-SE", "Allvarliga eller"), ("es-ES", "Si un mueble"), ("it-IT", "Se il mobile"),
    ("pt-PT", "As quedas"), ("pt-BR", "As quedas"), ("ca-ES", "Si un mueble"),
    ("gl-ES", "Si un mueble"), ("eu-ES", "Si un mueble"),
])
def test_warnings_in_every_language(lang, start):
    said = warnings_in(TEXT, lang)
    assert len(said) == 1 and said[0].startswith(start) and said[0].endswith(".")


def test_no_warnings():
    assert warnings_in("1\n2\n3\nBILLY", "da-DK") == []


def _block(*papers):
    return '"assembly":{"header":"Samlevejledning","attachments":' + json.dumps(
        [{"id": i, "url": f"https://www.ikea.com/dk/da/assembly_instructions/{n.split()[0].lower()}__AA-1.pdf", "label": n}
         for i, n in papers]) + "}"


RAIL = _block(("705.986.37", "SKOGHALL Håndklædestang"))
BILLY = _block(("002.638.50", "BILLY Reol"))


@pytest.mark.parametrize("html", [RAIL + BILLY, BILLY + RAIL])
def test_only_the_products_own_instructions(html):
    """The page has other products' too, in an order that changes: a bookcase isn't built as a towel rail."""
    got = instructions_in("{" + html + "}", "00263850", "https://www.ikea.com/dk/da/p/billy-reol-hvid-00263850/")
    assert [d["title"] for d in got] == ["BILLY Reol"]


def test_a_combination_has_its_parts():
    both = _block(("002.638.50", "BILLY Reol"), ("502.755.58", "OXBERG Panel-/vitrinelåge"))
    got = instructions_in(RAIL + both, "s69281776", "https://www.ikea.com/dk/da/p/billy-oxberg-reol-s69281776/")
    assert [d["title"] for d in got] == ["BILLY Reol", "OXBERG Panel-/vitrinelåge"]


def test_none_of_its_own_is_none():
    assert instructions_in(RAIL, "00263850", "https://www.ikea.com/dk/da/p/billy-reol-hvid-00263850/") == []
