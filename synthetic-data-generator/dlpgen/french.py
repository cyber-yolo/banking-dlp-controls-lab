"""French document builders for the benchmark corpus.

Every sensitive value goes through Draft.add, which leaves a placeholder in the text.
Offsets are computed once the whole document is laid out, so the ground truth cannot
drift from the wording. A value appears exactly once per document.
"""

from __future__ import annotations

import random
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta

from dlpgen import french_text as t
from dlpgen import values as v
from dlpgen.records import Document, Section

STRUCTURES = ("tabular", "prose")
IDENTIFIER_TYPES = ("iban_ch", "iban_lu", "client_id", "card_number")
RE_PLACEHOLDER = re.compile("\ue000(\\d+)\ue001")


@dataclass
class Value:
    type: str
    value: str
    source_string: str
    holder_name: str
    char_start: int = -1
    char_end: int = -1

    @property
    def partial_key(self) -> str | None:
        """Last four characters, for the types that can survive as a partial identifier."""
        return self.value[-4:] if self.type in IDENTIFIER_TYPES else None


class NamePool:
    """Holder names in seeded order. A full name is used once per corpus."""

    def __init__(self, rng: random.Random):
        self.names = [(first, last) for first in v.FIRST_NAMES for last in v.LAST_NAMES]
        rng.shuffle(self.names)

    def take(self, excluded_last_names: set[str]) -> tuple[str, str]:
        for index, (_, last) in enumerate(self.names):
            if last not in excluded_last_names:
                return self.names.pop(index)
        raise ValueError("Not enough distinct names for this corpus size")


@dataclass
class Draft:
    """Values of one document, drawn from its own RNG."""

    rng: random.Random
    names: NamePool
    country: str
    grouped: bool
    values: list[Value] = field(default_factory=list)
    last_names: set[str] = field(default_factory=set)

    def add(self, type_: str, value: str, holder: str, source_string: str | None = None) -> str:
        self.values.append(Value(type_, value, source_string or value, holder))
        return f"\ue000{len(self.values) - 1}\ue001"

    def _draw(self, factory: Callable[[], str], partial: bool = False) -> str:
        """Draw until the value is new in this document, and its last four characters too if partial."""
        used = {value.partial_key if partial else value.value for value in self.values}
        while True:
            value = factory()
            if (value[-4:] if partial else value) not in used:
                return value

    def holder(self) -> tuple[str, str]:
        """Return the holder name and its placeholder. Last names differ within a document."""
        first, last = self.names.take(self.last_names)
        self.last_names.add(last)
        name = f"{first} {last}"
        return name, self.add("holder_name", name, name)

    def iban(self, holder: str) -> str:
        iban = self._draw(lambda: v.synthetic_iban(self.rng, self.country), partial=True)
        return self.add(f"iban_{self.country.lower()}", iban, holder, v.format_iban(iban, self.grouped))

    def client_id(self, holder: str) -> str:
        return self.add("client_id", self._draw(lambda: v.client_id(self.rng), partial=True), holder)

    def card(self, holder: str) -> str:
        return self.add("card_number", self._draw(lambda: v.sample_test_pan(self.rng), partial=True), holder)

    def date_of_birth(self, holder: str) -> str:
        def factory() -> str:
            return (date(1950, 1, 1) + timedelta(days=self.rng.randint(0, 18_000))).strftime("%d.%m.%Y")

        return self.add("kyc_date_of_birth", self._draw(factory), holder)

    def address(self, holder: str) -> str:
        def factory() -> str:
            street, postcode, city = self.rng.choice(t.ADDRESSES[self.country])
            return f"{street} {self.rng.randint(1, 99)}, {postcode} {city}"

        return self.add("kyc_address", self._draw(factory), holder)

    def id_document(self, holder: str) -> str:
        return self.add("kyc_id_document", self._draw(lambda: f"SYN-DOC-{self.rng.randint(0, 999_999):06d}"), holder)

    def date(self) -> str:
        day = date(2026, 1, 5) + timedelta(days=self.rng.randint(0, 340))
        return f"{day.day if day.day > 1 else '1er'} {t.MONTHS[day.month - 1]} {day.year}"

    def fields(self) -> dict[str, str]:
        """Fresh context details for one sentence."""
        return {
            "month": self.rng.choice(t.MONTHS),
            "years": str(self.rng.randint(3, 15)),
            "amount": f"{self.rng.randint(8, 180) * 5} 000",
            "currency": v.CURRENCY[self.country],
            "risk": self.rng.choice(t.RISK_PROFILES),
        }

    def finish(self, document: Document) -> str:
        """Lay out the document, replace the placeholders and record the offsets."""
        template = "\n".join(document.lines()) + "\n"
        text, position = "", 0
        for match in RE_PLACEHOLDER.finditer(template):
            value = self.values[int(match.group(1))]
            text += template[position:match.start()]
            value.char_start = len(text)
            text += value.source_string
            value.char_end = len(text)
            position = match.end()
        self.values.sort(key=lambda value: value.char_start)
        return text + template[position:]


# --- Tabular extracts: French versions of the iban, client_id, kyc and card_pan builders ------


def iban_section(draft: Draft, count: int) -> tuple[str, str, Section]:
    rows = []
    for _ in range(count):
        name, placeholder = draft.holder()
        rows.append([placeholder, draft.iban(name), v.sample_test_bic(draft.rng, draft.country), v.CURRENCY[draft.country]])
    section = Section("Comptes clients", ["Titulaire", "IBAN", "BIC", "Devise"], rows)
    return "Relevé des comptes clients", draft.rng.choice(t.IBAN_CONTEXTS), section


def client_id_section(draft: Draft, count: int) -> tuple[str, str, Section]:
    rows = []
    for _ in range(count):
        name, placeholder = draft.holder()
        rows.append([draft.client_id(name), placeholder, draft.rng.choice(t.SEGMENTS).capitalize()])
    section = Section("Clients", ["Numéro client", "Nom du client", "Segment"], rows)
    return "Liste des clients", draft.rng.choice(t.CLIENT_ID_CONTEXTS), section


def kyc_section(draft: Draft, count: int) -> tuple[str, str, Section]:
    rng, rows = draft.rng, []
    for _ in range(count):
        name, placeholder = draft.holder()
        rows.append([
            draft.client_id(name),
            placeholder,
            draft.date_of_birth(name),
            draft.address(name),
            draft.id_document(name),
            rng.choice(["Faible", "Moyen", "Élevé"]),
            rng.choice(["Non", "Non", "Oui"]),
            rng.choice(["Héritage", "Vente d'entreprise", "Salaire", "Immobilier"]),
        ])
    headers = [
        "Numéro client", "Nom", "Date de naissance", "Adresse", "Pièce d'identité", "Niveau de risque", "PPE",
        "Origine du patrimoine",
    ]
    return "Dossier de revue KYC", rng.choice(t.KYC_CONTEXTS), Section("Vérifications client", headers, rows)


def card_section(draft: Draft, count: int) -> tuple[str, str, Section]:
    rows = []
    for _ in range(count):
        name, placeholder = draft.holder()
        rows.append([placeholder, draft.card(name), "12/30"])
    section = Section("Cartes", ["Titulaire de la carte", "Numéro de carte", "Échéance"], rows)
    return "Demandes de cartes", draft.rng.choice(t.CARD_CONTEXTS), section


# Sections of each extract, with the range of rows. Every extract holds IBANs, so that the
# compact or grouped format drawn for the document always applies to something.
EXTRACTS = {
    "client_accounts": ((client_id_section, 4, 5), (iban_section, 5, 6)),
    "kyc_accounts": ((kyc_section, 4, 5), (iban_section, 4, 5)),
    "card_accounts": ((iban_section, 6, 7), (card_section, 2, 3)),
}


def build_extract(draft: Draft, template: str) -> str:
    parts = [section(draft, draft.rng.randint(low, high)) for section, low, high in EXTRACTS[template]]
    return draft.finish(Document(
        title=" / ".join(title for title, _, _ in parts),
        context=" ".join(context for _, context, _ in parts),
        sections=[section for _, _, section in parts],
    ))


# --- Prose client note --------------------------------------------------------------------


def build_client_note(draft: Draft, template: str) -> str:
    """A client file note of 120 to 300 words, in sentences."""
    rng = draft.rng
    name, holder = draft.holder()

    def sentence(pattern: str, **values: str) -> str:
        return pattern.format(**draft.fields(), **values)

    opening = sentence(
        rng.choice(t.NOTE_OPENINGS),
        date=draft.date(), holder=holder, client_id=draft.client_id(name), segment=rng.choice(t.SEGMENTS),
    )
    background = [sentence(pattern) for pattern in rng.sample(t.NOTE_BACKGROUNDS, 3)]
    if rng.random() < 0.5:
        accounts = sentence(rng.choice(t.NOTE_ONE_ACCOUNT), iban_1=draft.iban(name))
    else:
        accounts = sentence(rng.choice(t.NOTE_TWO_ACCOUNTS), iban_1=draft.iban(name), iban_2=draft.iban(name))
    purpose = [sentence(rng.choice(variants)) for variants in t.NOTE_PURPOSES[template]]
    closing = [sentence(pattern) for pattern in rng.sample(t.NOTE_CLOSINGS, 2)]
    paragraphs = [" ".join([opening, *background]), " ".join([purpose[0], accounts, purpose[1]]), " ".join([purpose[2], *closing])]
    return draft.finish(Document(title=rng.choice(t.NOTE_TITLES), context=None, notes="\n\n".join(paragraphs).split("\n")))


# --- Negatives ----------------------------------------------------------------------------


def build_notice(draft: Draft, template: str) -> str:
    """N1: ordinary business content."""
    title, paragraphs = t.NOTICES[template]
    details = {
        "date": draft.date(),
        "count": draft.rng.choice(("Trois", "Quatre", "Cinq")),
        "floor": draft.rng.choice(("premier", "deuxième", "troisième", "quatrième")),
    }
    text = "\n\n".join(paragraphs).format(**{**details, "count": details["count"].lower()})
    # A number that opens a sentence takes a capital.
    text = re.sub(r"(?<=\. )[a-z]", lambda match: match.group().upper(), text)
    return draft.finish(Document(title=title.format(**details), context=None, notes=text.split("\n")))


def _near_misses(draft: Draft) -> dict[str, str]:
    """Two of each: wrong IBAN check digits, 7-digit client IDs, 16 digits that fail the Luhn check."""
    rng, out = draft.rng, {}
    for index in (1, 2):
        out[f"iban_{index}"] = v.format_iban(v.invalid_iban(rng, draft.country), draft.grouped)
        out[f"client_id_{index}"] = f"CLT-{rng.randint(0, 9_999_999):07d}"
        out[f"card_{index}"] = v.invalid_pan(rng)
    return out


def build_near_miss(draft: Draft, template: str) -> str:
    """N2: strings shaped like identifiers. No name, so that any finding is a false positive."""
    values = _near_misses(draft)
    if template == "near_miss_note":
        paragraphs = [paragraph.format(date=draft.date(), **values) for paragraph in t.NEAR_MISS_NOTE]
        return draft.finish(Document(t.NEAR_MISS_TITLE, None, notes="\n\n".join(paragraphs).split("\n")))
    rows = [[value, t.NEAR_MISS_REASONS[key.rsplit("_", 1)[0]], draft.date()] for key, value in values.items()]
    draft.rng.shuffle(rows)
    section = Section("Références rejetées", ["Référence", "Motif du rejet", "Date de saisie"], rows)
    return draft.finish(Document(t.NEAR_MISS_TITLE, draft.rng.choice(t.NEAR_MISS_CONTEXTS), [section]))


# template name: (structure, builder)
TEMPLATES = {
    **{name: ("tabular", build_extract) for name in EXTRACTS},
    **{name: ("prose", build_client_note) for name in t.NOTE_PURPOSES},
    **{name: ("prose", build_notice) for name in t.NOTICES},
    "near_miss_table": ("tabular", build_near_miss),
    "near_miss_note": ("prose", build_near_miss),
}
SENSITIVE_TEMPLATES = {"tabular": tuple(EXTRACTS), "prose": tuple(t.NOTE_PURPOSES)}
NEGATIVE_TEMPLATES = {"N1": tuple(t.NOTICES), "N2": ("near_miss_table", "near_miss_note")}
