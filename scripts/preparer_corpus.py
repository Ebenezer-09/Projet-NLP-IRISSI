#!/usr/bin/env python3
"""Audit the pinned Hugging Face corpus and export its cleaned official splits."""

import argparse
import csv
import hashlib
import io
import json
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
DATASET = "JusteLeo/French-emotion"
REVISION = "0ec6942f2d25b2986ca640c805cfa4cfd58ce9bb"
SOURCE = f"https://huggingface.co/datasets/{DATASET}/resolve/{REVISION}"
SPLITS = ("train", "validation", "test")
LABELS = ("colere", "degout", "joie", "neutre", "peur", "surprise", "tristesse")
EXPECTED = {"train": 1400, "validation": 300, "test": 300}
SOURCE_HASHES = {
    "train": "66d981bb4b7ad3d5fbe0bb7fe287814b3c856820c13a7f6b5c1a72931c86e7b8",
    "validation": "125930c159d4b31d1f60802990408c281c467b51a5a7be9f39bdaa90fbe8ff34",
    "test": "6b6c67a873ffae604648e987f9c3da7cac97450ea258b555158486c52464ac52",
}
KEEP_ORDER = {"test": 0, "validation": 1, "train": 2}
FIELDS = ("id", "text", "label", "split", "source_row")


def digest(content):
    return hashlib.sha256(content).hexdigest()


def normalized(text):
    """Build a grouping key while leaving the exported text untouched."""
    text = text.replace("’", "'")
    return " ".join(unicodedata.normalize("NFC", text.casefold()).split())


def read_official(source_dir):
    rows = []
    fingerprints = {}
    for split in SPLITS:
        if source_dir is None:
            with urlopen(f"{SOURCE}/{split}.csv", timeout=30) as response:
                content = response.read()
        else:
            content = (source_dir / f"{split}.csv").read_bytes()
        fingerprints[split] = digest(content)
        if fingerprints[split] != SOURCE_HASHES[split]:
            raise ValueError(f"Le CSV {split} ne correspond pas à la révision {REVISION}")
        reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""))
        if reader.fieldnames != ["text", "label"]:
            raise ValueError(f"Colonnes inattendues dans {split}.csv : {reader.fieldnames}")
        counts = Counter()
        for index, row in enumerate(reader, start=1):
            label, text = row["label"], row["text"]
            if None in row or label not in LABELS or not text or not normalized(text):
                raise ValueError(f"Enregistrement invalide dans {split}.csv à la position {index}")
            rows.append(dict(id=f"fe-{split}-{index:05d}", text=text, label=label,
                             split=split, source_row=index))
            counts[label] += 1
        if counts != Counter({label: EXPECTED[split] for label in LABELS}):
            raise ValueError(f"Distribution inattendue dans {split}.csv : {dict(counts)}")
    return rows, fingerprints


def compare_local(local_dir, official_rows):
    """Compare multisets because repeated text/label pairs must count twice."""
    local = Counter()
    for label in LABELS:
        for path in sorted((local_dir / label).glob("*.txt")):
            text = path.read_text(encoding="utf-8").removesuffix("\n")
            if not normalized(text):
                raise ValueError(f"Fichier texte vide : {path}")
            local[(text, label)] += 1
    official = Counter((row["text"], row["label"]) for row in official_rows)
    missing = sum((official - local).values())
    extra = sum((local - official).values())
    if missing or extra:
        raise ValueError(f"Corpus local différent : {missing} paires manquantes, {extra} en surplus")
    return sum(local.values())


def group_rows(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row["text"])].append(row)
    return groups


def summarize_groups(groups):
    repeated = [group for group in groups.values() if len(group) > 1]
    return {
        "duplicate_groups": len(repeated),
        "cross_split_groups": sum(len({row["split"] for row in group}) > 1 for group in repeated),
        "label_conflict_groups": sum(len({row["label"] for row in group}) > 1 for group in repeated),
    }


def clean(rows, groups):
    exclusions = {}
    decisions = []
    for key, group in groups.items():
        if len(group) == 1:
            continue
        conflict = len({row["label"] for row in group}) > 1
        ranked = sorted(group, key=lambda row: (KEEP_ORDER[row["split"]], row["source_row"]))
        retained = None if conflict else ranked[0]["id"]
        reason = "conflicting_labels" if conflict else "same_label_duplicate"
        group_id = digest(key.encode("utf-8"))
        removed = [row for row in ranked if row["id"] != retained]
        for row in removed:
            exclusions[row["id"]] = dict(row, reason=reason, group_sha256=group_id,
                                         retained_id=retained or "")
        decisions.append({
            "group_sha256": group_id,
            "reason": reason,
            "members": [{field: row[field] for field in ("id", "split", "label")} for row in ranked],
            "retained_id": retained,
            "excluded_ids": [row["id"] for row in removed],
        })
    return ([row for row in rows if row["id"] not in exclusions],
            [exclusions[row["id"]] for row in rows if row["id"] in exclusions], decisions)


def describe(rows):
    counts = Counter((row["split"], row["label"]) for row in rows)
    lengths = [len(row["text"]) for row in rows]
    return {
        "total": len(rows),
        "counts": {split: {label: counts[split, label] for label in LABELS} for split in SPLITS},
        "text_length_characters": {
            "min": min(lengths), "median": statistics.median(lengths), "max": max(lengths),
        },
    }


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="Dossier contenant les trois CSV de la révision fixée")
    parser.add_argument("--local-dir", type=Path, default=ROOT / "Documents_emotions")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "donnees" / "french_emotion")
    args = parser.parse_args()

    rows, fingerprints = read_official(args.source_dir)
    local_count = compare_local(args.local_dir, rows)
    normalized_groups = group_rows(rows, normalized)
    retained, excluded, decisions = clean(rows, normalized_groups)
    after = summarize_groups(group_rows(retained, normalized))
    if after["duplicate_groups"] or len(retained) + len(excluded) != len(rows):
        raise ValueError("Contrôle du nettoyage échoué")
    report = {
        "dataset": DATASET, "revision": REVISION, "source_csv_sha256": fingerprints,
        "local_text_label_pairs_matched": local_count,
        "quality_checks": {"missing_or_invalid_labels": 0, "blank_texts": 0, "utf8_decode_errors": 0},
        "before": describe(rows), "after": describe(retained),
        "exact_groups_before": summarize_groups(group_rows(rows, lambda text: text)),
        "normalized_groups_before": summarize_groups(normalized_groups),
        "normalized_groups_after": after,
        "excluded_rows_by_reason": dict(Counter(row["reason"] for row in excluded)),
        "decisions": decisions,
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.output_dir / "corpus.csv", retained, FIELDS)
    write_csv(args.output_dir / "exclusions.csv", excluded, (*FIELDS, "reason", "group_sha256", "retained_id"))
    (args.output_dir / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} lignes auditées, {len(retained)} conservées, {len(excluded)} exclues ; "
          f"{after['cross_split_groups']} doublon normalisé entre partitions.")


if __name__ == "__main__":
    main()
