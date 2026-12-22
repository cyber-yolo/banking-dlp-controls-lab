"""Benchmark corpus: French documents with an instance-level ground truth.

Layout of a corpus folder:

- ``documents/<doc_id>.txt``: the documents, UTF-8, line feeds only;
- ``documents.jsonl``: one record per document;
- ``instances.jsonl``: one record per sensitive value, with character offsets;
- ``manifest.json``: generator version and commit, seed, sizes, SHA-256 of every file.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import subprocess
from pathlib import Path

import yaml

from dlpgen import __version__
from dlpgen import values as v
from dlpgen.french import NEGATIVE_TEMPLATES, SENSITIVE_TEMPLATES, STRUCTURES, TEMPLATES, Draft, NamePool
from dlpgen.generate import prepare_output, sha256_file
from dlpgen.validate import RE_IBAN, scan_text

# Any four consecutive items are balanced on both factors, and so is any pair.
COUNTRY_AND_FORMAT = (("CH", "compact"), ("LU", "grouped"), ("CH", "grouped"), ("LU", "compact"))
RE_CLIENT_ID = re.compile(r"\bCLT-\d{8}\b")


def load_phase(config_path: Path, phase: str) -> dict:
    config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
    if phase not in config["phases"]:
        raise ValueError(f"Unknown phase {phase}: expected one of {', '.join(config['phases'])}")
    return {"phase": phase, "profile": config["profile"], "output_dir": config["output_dir"], **config["phases"][phase]}


def generator_commit(draft: bool = False) -> str:
    """Commit of the generator code. Uncommitted code is refused unless the corpus is a draft."""
    folder = Path(__file__).resolve().parents[1]

    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True, check=True).stdout.strip()

    try:
        git("ls-files", "--error-unmatch", "dlpgen/generate.py")
        commit = git("rev-parse", "HEAD")
        dirty = bool(git("status", "--porcelain", "--", "."))
    except (OSError, subprocess.CalledProcessError):
        if draft:
            return "unknown"
        raise RuntimeError("Generator commit unknown: run from a git clone, or pass --draft for a trial") from None
    if dirty and not draft:
        raise RuntimeError("The generator has uncommitted changes: commit them, or pass --draft for a trial")
    return f"{commit}-dirty" if dirty else commit


def _cycle(rng: random.Random, items: tuple, count: int) -> list:
    """Seeded order in which every item comes back once before any repeats."""
    out = []
    while len(out) < count:
        out += rng.sample(items, len(items))
    return out[:count]


def plan(settings: dict) -> list[dict]:
    """Every document of a phase, with its template, country and IBAN format."""
    rng = random.Random(f"{settings['seed']}:{settings['phase']}:plan")
    documents = []

    def add(kind: str, prefix: str, templates: list[str], offset: int = 0) -> None:
        draws = [COUNTRY_AND_FORMAT[(offset + i) % 4] for i in range(len(templates))]
        rng.shuffle(draws)
        first = sum(document["prefix"] == prefix for document in documents) + 1
        for number, (template, (country, iban_format)) in enumerate(zip(templates, draws), start=first):
            documents.append({
                "prefix": prefix,
                "doc_id": f"{settings['phase']}-{prefix}-{number:02d}",
                "kind": kind,
                "template": template,
                "structure": TEMPLATES[template][0],
                # An N1 document holds no banking value: neither field applies.
                "country": None if kind == "N1" else country,
                "iban_format": None if kind == "N1" else iban_format,
            })

    for kind, sizes in (("sensitive", settings["sensitive"]), ("sibling", settings["siblings"])):
        offset = 0
        for structure in STRUCTURES:
            prefix = structure if kind == "sensitive" else "sibling"
            add(kind, prefix, _cycle(rng, SENSITIVE_TEMPLATES[structure], sizes[structure]), offset)
            offset += sizes[structure]
    for kind, count in settings["negatives"].items():
        add(kind, kind.lower(), _cycle(rng, NEGATIVE_TEMPLATES[kind], count))
    return documents


def _jsonl(records: list[dict]) -> str:
    return "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records)


def _write(path: Path, text: str) -> str:
    """Write bytes, so that no platform changes the line endings, and return their SHA-256."""
    data = text.encode("utf-8")
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def generate_corpus(settings: dict, output_dir: Path, commit: str) -> Path:
    output_dir = Path(output_dir).resolve()
    prepare_output(output_dir)
    (output_dir / "documents").mkdir()
    names = NamePool(random.Random(f"{settings['seed']}:{settings['phase']}:names"))

    documents, instances, templates, files = [], [], {}, {}
    for item in plan(settings):
        doc_id = item["doc_id"]
        rng = random.Random(f"{settings['seed']}:{doc_id}")
        draft = Draft(rng, names, item["country"] or "CH", item["iban_format"] == "grouped")
        text = TEMPLATES[item["template"]][1](draft, item["template"])
        digest = _write(output_dir / "documents" / f"{doc_id}.txt", text)
        templates[doc_id] = item["template"]
        files[f"documents/{doc_id}.txt"] = digest
        documents.append({
            "doc_id": doc_id,
            "phase": settings["phase"],
            "kind": item["kind"],
            "structure": item["structure"],
            "country": item["country"],
            "iban_format": item["iban_format"],
            "generator_commit": commit,
            "seed": settings["seed"],
            "sha256": digest,
            "indexed": item["kind"] == "sensitive",
        })
        instances += [
            {
                "instance_id": f"{doc_id}-i{number:02d}",
                "doc_id": doc_id,
                "type": value.type,
                "value": value.value,
                "source_string": value.source_string,
                "holder_name": value.holder_name,
                "char_start": value.char_start,
                "char_end": value.char_end,
                "partial_key": value.partial_key,
            }
            for number, value in enumerate(draft.values, start=1)
        ]

    files["documents.jsonl"] = _write(output_dir / "documents.jsonl", _jsonl(documents))
    files["instances.jsonl"] = _write(output_dir / "instances.jsonl", _jsonl(instances))
    manifest = {
        "generator": "dlpgen",
        "version": __version__,
        "generator_commit": commit,
        "synthetic_marker": v.BANNER,
        **{key: settings[key] for key in ("profile", "phase", "seed", "sensitive", "negatives", "siblings")},
        "templates": templates,
        "sha256": files,
    }
    _write(output_dir / "manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return output_dir / "manifest.json"


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def validate_corpus(corpus_dir: Path) -> list[str]:
    """Check hashes, markers, the ground truth offsets and the absence of valid values in negatives."""
    corpus_dir = Path(corpus_dir)
    manifest = json.loads((corpus_dir / "manifest.json").read_text(encoding="utf-8"))
    errors = []
    for name, digest in manifest["sha256"].items():
        if not (corpus_dir / name).is_file():
            errors.append(f"{name}: missing file")
        elif sha256_file(corpus_dir / name) != digest:
            errors.append(f"{name}: hash mismatch")
    if errors:
        return errors

    documents = _read_jsonl(corpus_dir / "documents.jsonl")
    expected = {f"{document['doc_id']}.txt" for document in documents}
    errors += [f"{path.name}: not in documents.jsonl" for path in (corpus_dir / "documents").iterdir() if path.name not in expected]
    by_document: dict[str, list[dict]] = {document["doc_id"]: [] for document in documents}
    for instance in _read_jsonl(corpus_dir / "instances.jsonl"):
        by_document[instance["doc_id"]].append(instance)

    for document in documents:
        doc_id = document["doc_id"]
        data = (corpus_dir / "documents" / f"{doc_id}.txt").read_bytes()
        text = data.decode("utf-8")
        if hashlib.sha256(data).hexdigest() != document["sha256"]:
            errors.append(f"{doc_id}: hash differs from documents.jsonl")
        errors += [f"{doc_id}: marker missing: {marker}" for marker in v.MARKERS if marker not in text]
        errors += [f"{doc_id}: {finding.rule}: {finding.detail}" for finding in scan_text(text)]
        for instance in by_document[doc_id]:
            if text[instance["char_start"]:instance["char_end"]] != instance["source_string"]:
                errors.append(f"{instance['instance_id']}: offsets do not match the text")
            if text.count(instance["source_string"]) != 1:
                errors.append(f"{instance['instance_id']}: value is not unique in the document")
        if document["kind"] in NEGATIVE_TEMPLATES:
            if by_document[doc_id]:
                errors.append(f"{doc_id}: negative document with ground truth values")
            if RE_CLIENT_ID.search(text) or any(_holds_valid_iban(m.group()) for m in RE_IBAN.finditer(text)):
                errors.append(f"{doc_id}: negative document with a valid identifier")
        elif not by_document[doc_id]:
            errors.append(f"{doc_id}: no ground truth value")
    return errors


def _holds_valid_iban(candidate: str) -> bool:
    compact = candidate.replace(" ", "")
    layout = v.IBAN_LAYOUT.get(compact[:2])
    return bool(layout) and len(compact) >= layout[2] and v.iban_is_valid(compact[:layout[2]])
