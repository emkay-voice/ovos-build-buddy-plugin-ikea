# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""IKEA assembly instructions for Build Buddy (ovos-skill-build-buddy).

Products are found with the search on IKEA's site for the user's country and
language, the instructions are the PDFs linked from the product page under
"Assembly and documents", and the safety warnings are read from the PDF's text,
where IKEA writes them in every language.
"""
import json
import re
import unicodedata

#: IKEA's country/language for each Emkay language. Brazil has no IKEA: Portugal's.
MARKETS = {
    "ca-ES": "es/ca", "da-DK": "dk/da", "de-DE": "de/de", "en-US": "us/en", "es-ES": "es/es",
    "eu-ES": "es/eu", "fr-FR": "fr/fr", "gl-ES": "es/gl", "it-IT": "it/it", "nb-NO": "no/no",
    "nl-NL": "nl/nl", "pt-BR": "pt/pt", "pt-PT": "pt/pt", "sv-SE": "se/sv",
}
SEARCH = "https://sik.search.blue.cdtapps.com/{market}/search-result-page"
HEADERS = {"User-Agent": "Mozilla/5.0 (OpenVoiceOS Build Buddy)"}

#: How IKEA heads each language's block of warnings in its PDFs.
HEADINGS = ["English", "Deutsch", "Français", "Nederlands", "Dansk", "Íslenska", "Norsk", "Suomi",
            "Svenska", "Česky", "Español", "Italiano", "Magyar", "Polski", "Eesti", "Latviešu",
            "Lietuvių", "Portugues", "Português", "Română", "Slovensky", "Български", "Hrvatski",
            "Ελληνικά", "Русский", "Українська", "Srpski", "Slovenščina", "Türkçe", "中文",
            "繁中", "日本語", "한국어", "Bahasa Indonesia", "Bahasa Malaysia", "عربي", "ไทย",
            "Català", "Galego", "Euskara"]
#: Which blocks to read for each language, best first.
WANTED = {
    "ca": ["Català", "Español", "English"], "da": ["Dansk"], "de": ["Deutsch"], "en": ["English"],
    "es": ["Español"], "eu": ["Euskara", "Español", "English"], "fr": ["Français"],
    "gl": ["Galego", "Español", "English"], "it": ["Italiano"], "nb": ["Norsk"],
    "nl": ["Nederlands"], "pt": ["Português", "Portugues"], "sv": ["Svenska"],
}


def market(lang):
    return MARKETS.get(lang) or MARKETS.get(next((k for k in MARKETS if k[:2] == (lang or "")[:2]), ""), "us/en")


def item_number(text):
    """IKEA's article number in what was said ("002.638.50", "00263850"), or None."""
    m = re.search(r"(?<!\d)(\d{3})[ .]?(\d{3})[ .]?(\d{2})(?!\d)", text or "")
    return "".join(m.groups()) if m else None


def warnings_in(text, lang):
    """The warning block for `lang` from IKEA's PDF text: its first two sentences, on one line."""
    lines = [l.strip() for l in (text or "").splitlines()]
    starts = {i: l for i, l in enumerate(lines) if l in HEADINGS}
    for heading in WANTED.get((lang or "en")[:2], ["English"]):
        for i, l in starts.items():
            if l != heading:
                continue
            end = next((j for j in sorted(starts) if j > i), len(lines))
            block = " ".join(x for x in lines[i + 1:end] if x)
            block = re.sub(r"\s+", " ", block).strip()
            if not block:
                continue
            # The block starts with a heading word ("ADVARSEL!", "WARNING!") – leave it out.
            first, _, rest = block.partition(" ")
            if first.rstrip("!").isupper() and rest:
                block = rest.lstrip("! ")
            sentences = re.findall(r"[^.!?]+[.!?]", block)
            if sentences:
                return [" ".join(s.strip() for s in sentences[:2])]
    return []


class IkeaSource:
    name = "ikea"
    browser_can_fetch = False     # the search and the PDFs can, IKEA's product pages can't

    def __init__(self, get=None):
        if get is None:
            import requests
            get = requests.get
        self._get = get
        self._pages = {}          # article number -> product page address

    def _search(self, query, lang, size=6):
        r = self._get(SEARCH.format(market=market(lang)), timeout=20, headers=HEADERS,
                      params={"q": query, "types": "PRODUCT", "size": size})
        r.raise_for_status()
        items = r.json()["searchResultPage"]["products"]["main"]["items"]
        found = []
        for item in items:
            p = item.get("product") or {}
            if not p.get("id"):
                continue
            self._pages[p["id"]] = p.get("pipUrl", "")
            name = " ".join(x for x in (p.get("name"), p.get("typeName")) if x)
            if p.get("itemMeasureReferenceText"):
                name += f", {p['itemMeasureReferenceText']}"
            found.append({"id": p["id"], "name": name, "image": p.get("mainImageUrl", "")})
        return found

    def find(self, query, lang):
        number = item_number(query)
        if number:
            return [p for p in self._search(number, lang) if p["id"] == number][:1]
        if re.search(r"\d{4,}", query or ""):
            return []             # a LEGO set number or something else, not IKEA's
        words = re.sub(r"(?i)\bikea\b", " ", query or "").strip()
        return self._search(words, lang)[:3] if words else []

    def get(self, product_id, lang):
        hits = [p for p in self._search(product_id, lang) if p["id"] == product_id]
        return hits[0] if hits else None

    def instructions(self, product_id, lang):
        page = self._pages.get(product_id) or (self.get(product_id, lang) and self._pages.get(product_id))
        if not page:
            return []
        r = self._get(page, timeout=30, headers=HEADERS)
        r.raise_for_status()
        return instructions_in(r.text, product_id, page)

    def warnings(self, text, lang):
        return warnings_in(text, lang)


def instructions_in(html, product_id="", page=""):
    """The assembly PDFs of this product from its IKEA page, in order: [{"url", "title"}].

    The page carries those of other products too ("goes well with"), and in an order
    that changes from one visit to the next. So only a set of documents that is the
    product's own counts: its article number is in it, or – for a combination (an
    "s" number), whose parts have numbers of their own – a series in its address
    (billy-oxberg-…). None is better than a bookcase built as a towel rail.
    """
    number = re.sub(r"\D", "", product_id or "")
    series = set(page.rstrip("/").rsplit("/", 1)[-1].lower().split("-"))
    own, named = [], []
    for m in re.finditer(r'"assembly":\s*(?={)', html):
        try:
            data, _ = json.JSONDecoder().raw_decode(html[m.end():])
        except ValueError:
            continue
        papers = [a for a in data.get("attachments") or [] if a.get("url", "").endswith(".pdf")]
        if number and number in (re.sub(r"\D", "", str(a.get("id") or "")) for a in papers):
            own = own or papers
        elif any(_series(a.get("label")) in series for a in papers):
            named = named or papers
    docs = [{"url": a["url"], "title": a.get("label", "")} for a in own or named]
    if not docs:
        docs = [{"url": u, "title": ""} for u in re.findall(r'https://www\.ikea\.com/[^"\s]*assembly_instructions/[^"\s]*\.pdf', html)
                if re.split("[-_]", u.rsplit("/", 1)[-1])[0].lower() in series]
    seen = set()
    return [d for d in docs if not (d["url"] in seen or seen.add(d["url"]))]


def _series(label):
    """"BILLY Reol" -> "billy", written as in an address (HJÄLPA -> hjalpa)."""
    first = (label or "").split(" ")[0].lower()
    return "".join(c for c in unicodedata.normalize("NFD", first) if not unicodedata.combining(c))
