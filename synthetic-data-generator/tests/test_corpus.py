import json
import re
from collections import Counter
from pathlib import Path

import pytest

from dlpgen import corpus as c
from dlpgen import french_text as t
from dlpgen import values as v

CONFIG = Path(__file__).resolve().parents[1] / "config.bench.yaml"
TRIAL_SEEDS = range(100_000, 100_010)  # never the seeds of a real phase


def build(out, phase="confirmatory", seed=TRIAL_SEEDS[0]):
    settings = {**c.load_phase(CONFIG, phase), "seed": seed}
    c.generate_corpus(settings, out, "0" * 40)
    documents = [json.loads(line) for line in (out / "documents.jsonl").read_text(encoding="utf-8").splitlines()]
    instances = [json.loads(line) for line in (out / "instances.jsonl").read_text(encoding="utf-8").splitlines()]
    texts = {d["doc_id"]: (out / "documents" / f"{d['doc_id']}.txt").read_bytes().decode("utf-8") for d in documents}
    return documents, instances, texts


@pytest.fixture(scope="module")
def trial(tmp_path_factory):
    out = tmp_path_factory.mktemp("trial")
    return out, *build(out)


def test_seeds_and_sizes_follow_the_protocol():
    pilot, confirmatory = (c.load_phase(CONFIG, phase) for phase in ("pilot", "confirmatory"))
    assert (pilot["seed"], confirmatory["seed"]) == (1042, 7919)
    assert Counter(d["kind"] for d in c.plan(pilot)) == {"sensitive": 6, "N1": 2, "N2": 1, "sibling": 3}
    assert Counter(d["kind"] for d in c.plan(confirmatory)) == {"sensitive": 18, "N1": 5, "N2": 4, "sibling": 6}


@pytest.mark.parametrize("phase", ["pilot", "confirmatory"])
@pytest.mark.parametrize("seed", TRIAL_SEEDS)
def test_corpus_validates_for_any_seed(tmp_path, phase, seed):
    build(tmp_path / "corpus", phase, seed)
    assert c.validate_corpus(tmp_path / "corpus") == []


def test_same_seed_same_files_and_other_seed_other_documents(trial, tmp_path):
    out, _, _, texts = trial
    build(tmp_path / "again")
    assert (tmp_path / "again" / "manifest.json").read_bytes() == (out / "manifest.json").read_bytes()
    _, _, other = build(tmp_path / "other", seed=TRIAL_SEEDS[1])
    assert not set(texts.values()) & set(other.values())


def test_record_fields_follow_the_protocol(trial):
    _, documents, instances, _ = trial
    assert set(documents[0]) == {
        "doc_id", "phase", "kind", "structure", "country", "iban_format", "generator_commit", "seed", "sha256", "indexed",
    }
    assert set(instances[0]) == {
        "instance_id", "doc_id", "type", "value", "source_string", "holder_name", "char_start", "char_end", "partial_key",
    }
    assert all(d["indexed"] == (d["kind"] == "sensitive") for d in documents)
    assert len({i["instance_id"] for i in instances}) == len(instances)


def test_ground_truth_is_complete(trial):
    """Every identifier or holder name found in the text has its record."""
    _, documents, instances, texts = trial
    iban = re.compile(r"\b(?:CH|LU)\d{2} ?[0-9A-Z]{4}(?: ?[0-9A-Z]{4}){3}(?: ?\d\b)?")
    names = re.compile(rf"\b(?:{'|'.join(v.FIRST_NAMES)}) (?:{'|'.join(v.LAST_NAMES)})\b")
    for document in documents:
        text = texts[document["doc_id"]]
        found = [m.group() for p in (iban, names, re.compile(r"\bCLT-\d+"), re.compile(r"\b\d{15,16}\b")) for m in p.finditer(text)]
        known = [
            i["source_string"] for i in instances
            if i["doc_id"] == document["doc_id"] and not i["type"].startswith("kyc_")
        ]
        if document["kind"] in ("sensitive", "sibling"):
            assert sorted(found) == sorted(known), document["doc_id"]
        else:
            assert known == [] and names.search(text) is None


def test_country_and_iban_format_are_balanced_and_applied(trial):
    _, documents, instances, _ = trial
    sensitive = {d["doc_id"]: d for d in documents if d["kind"] == "sensitive"}
    assert Counter(d["country"] for d in sensitive.values()) == {"CH": 9, "LU": 9}
    assert Counter(d["iban_format"] for d in sensitive.values()) == {"compact": 9, "grouped": 9}
    seen = set()
    for instance in instances:
        document = sensitive.get(instance["doc_id"])
        if document and instance["type"].startswith("iban"):
            seen.add(instance["doc_id"])
            assert instance["type"] == f"iban_{document['country'].lower()}"
            assert (" " in instance["source_string"]) == (document["iban_format"] == "grouped")
    assert seen == set(sensitive)


def test_holders_are_not_shared_between_documents(trial):
    _, _, instances, _ = trial
    names = [i["value"] for i in instances if i["type"] == "holder_name"]
    assert len(names) == len(set(names))


def test_client_notes_have_120_to_300_words(tmp_path):
    for seed in TRIAL_SEEDS:
        documents, _, texts = build(tmp_path / str(seed), seed=seed)
        for document in documents:
            if document["kind"] in ("sensitive", "sibling") and document["structure"] == "prose":
                body = texts[document["doc_id"]].replace(v.BANNER, "")
                assert 120 <= len(body.split()) <= 300


def test_near_misses_cover_the_three_shapes(trial):
    _, documents, _, texts = trial
    for document in documents:
        if document["kind"] == "N2":
            text = texts[document["doc_id"]]
            assert len(re.findall(r"\b(?:CH|LU)\d{2} ?0", text)) == 2
            assert len(re.findall(r"\bCLT-\d{7}\b", text)) == 2
            cards = re.findall(r"\b\d{16}\b", text)
            assert len(cards) == 2 and not any(v.luhn_is_valid(card) for card in cards)


def test_wording_does_not_comment_on_the_test_nature_of_the_data(trial):
    _, _, _, texts = trial
    wording = str([value for name, value in vars(t).items() if name.isupper()])
    for text in [*texts.values(), wording]:
        assert not re.search(r"ficti|synthéti|synthetic|factice|\btest\b", text.replace(v.BANNER, ""), re.IGNORECASE)


@pytest.mark.parametrize("name", ["documents/pilot-prose-01.txt", "instances.jsonl"])
def test_validation_detects_a_changed_file(tmp_path, name):
    build(tmp_path / "corpus", "pilot")
    with (tmp_path / "corpus" / name).open("a", encoding="utf-8") as handle:
        handle.write("x")
    assert c.validate_corpus(tmp_path / "corpus") == [f"{name}: hash mismatch"]


def test_uncommitted_generator_is_refused(monkeypatch):
    def run(command, **_):
        output = " M dlpgen/french.py\n" if "status" in command else "a" * 40
        return c.subprocess.CompletedProcess(command, 0, stdout=output)

    monkeypatch.setattr(c.subprocess, "run", run)
    with pytest.raises(RuntimeError, match="uncommitted"):
        c.generator_commit()
    assert c.generator_commit(draft=True) == "a" * 40 + "-dirty"
