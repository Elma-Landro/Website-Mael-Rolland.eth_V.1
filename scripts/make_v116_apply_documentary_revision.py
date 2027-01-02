#!/usr/bin/env python3
"""Replay the frozen documentary v115 -> v116 revision, without editing v115.

The small, ordered delta is a transcription of the reviewed changes in PR
#146. It contains only modified entity fields, the four appended entities,
metadata changes, and relation splices in ORIGINAL v115 array coordinates.
Unchanged records (including historical ops) come from v115, not a second
snapshot. This applicator does not decide new scientific corrections.

Usage:
    python3 scripts/make_v116_apply_documentary_revision.py --dry-run
    python3 scripts/make_v116_apply_documentary_revision.py --output /tmp/v116.json
    python3 scripts/make_v116_apply_documentary_revision.py
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys


REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "grc20-these-mael-rolland-v115.json"
TARGET = REPO / "grc20-these-mael-rolland-v116.json"
DELTA = REPO / "docs/audits/data/grc20-v116-documentary-delta.json"
SOURCE_SHA = "eac0d62a7c0b0ced2672b20c83317335a1d0670dd9295e1dac53a88d1fd4de43"
TARGET_SHA = "9752bcea40ab1c420b2cebd0c1438eede1bfd1fbf9e0633fdb59cccba0011472"
DELTA_SHA = "06a660165353183154355eedda30a517963dc6137483fee47e95ae7cdb85d868"
METADATA_FIELDS = {"note", "version", "entity_count", "relation_count"}
ENTITY_FIELDS = {"name", "description", "attributes", "types"}
ADDED_IDS = [
    "feacb06de42a0726e012246988df62f8",
    "0c1b6c6a160639572472bb6694018c6d",
    "eacb6e772adf8f3377e65d5e4ed45465",
    "93230ecb98617fc8b27655660679026d",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compact(obj) -> bytes:
    # Preserve insertion order: the reviewed JSON is not sorted.
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def serialize(obj) -> bytes:
    # Both original snapshots use UTF-8, indent=2, no final line feed.
    return json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")


def triplet(relation):
    return relation["from"], relation["type"], relation["to"]


def repeated(values):
    return Counter({value: count for value, count in Counter(values).items() if count > 1})


def integrity(graph, entity_count, relation_count):
    """Report legacy exceptions explicitly; reject any missing type/ID."""
    entities, relations = graph["entities"], graph["relations"]
    require(len(entities) == entity_count, "wrong entity count")
    require(len(relations) == relation_count, "wrong relation count")
    require(graph["space"]["entity_count"] == entity_count, "space.entity_count mismatch")
    require(graph["space"]["relation_count"] == relation_count, "space.relation_count mismatch")
    ids = [entity.get("id") for entity in entities]
    require(all(isinstance(value, str) and value for value in ids), "missing entity ID")
    require(len(set(ids)) == len(ids), "duplicate entity IDs")
    rel_ids = [r["id"] for r in relations if "id" in r]
    require(all(isinstance(value, str) and value for value in rel_ids), "empty explicit relation ID")
    require(len(set(rel_ids)) == len(rel_ids), "duplicate explicit relation IDs")
    types = {obj["id"] for obj in graph["types"]}
    rel_types = {obj["id"] for obj in graph["relation_types"]}
    require(all(r["type"] in rel_types for r in relations), "unknown relation type")
    for entity in entities:
        refs = entity.get("types", []) + ([entity["type"]] if "type" in entity else [])
        require(all(ref in types for ref in refs), "unknown entity type")
    entity_id_set = set(ids)
    dangling = Counter(compact(r) for r in relations
                       if r["from"] not in entity_id_set or r["to"] not in entity_id_set)
    duplicates = repeated(triplet(r) for r in relations)
    homonyms = repeated((e.get("name"), tuple(sorted(e.get("types", [])))) for e in entities)
    return {
        "ids": ids, "rel_ids": set(rel_ids), "dangling": dangling,
        "duplicates": duplicates, "homonyms": homonyms,
        "idless": len(relations) - len(rel_ids),
    }


def apply_revision(source_bytes: bytes, delta_bytes: bytes) -> bytes:
    """Return exact reviewed v116 bytes; validate before returning any result."""
    require(sha256(source_bytes) == SOURCE_SHA, "unexpected v115 source SHA-256")
    require(sha256(delta_bytes) == DELTA_SHA, "unexpected revision delta SHA-256")
    graph = json.loads(source_bytes)
    delta = json.loads(delta_bytes)
    require(serialize(graph) == source_bytes, "unexpected source JSON format")
    require(list(graph) == ["space", "types", "relation_types", "entities", "relations", "ops"],
            "unexpected graph structure")
    require(graph["space"]["version"] == "v115", "unexpected source graph version")
    require(delta["format"] == "grc20-v116-documentary-delta-v1"
            and delta["source_sha256"] == SOURCE_SHA and delta["target_sha256"] == TARGET_SHA,
            "unexpected delta metadata")

    before = integrity(graph, 2293, 20211)
    require(sum(before["dangling"].values()) == 1 and len(before["duplicates"]) == 1,
            "unexpected legacy relation exception")
    require(before["idless"] == 2153, "unexpected source count of ID-less relations")

    # Pin all non-revised top-level collections independently of the final byte hash.
    immutable = {key: sha256(compact(graph[key])) for key in ("types", "relation_types", "ops")}
    metadata = delta["space_updates"]
    require(set(metadata) == METADATA_FIELDS, "metadata patch scope changed")
    for key, update in metadata.items():
        require(graph["space"][key] == update["before"], f"metadata precondition failed: {key}")
        graph["space"][key] = update["after"]

    edits = delta["entity_updates"]
    require(len(edits) == 127, "wrong number of existing entity edits")
    prev_index = -1
    for edit in edits:
        index = edit["index"]
        require(type(index) is int and prev_index < index < len(graph["entities"]),
                "entity indices not strictly ordered in source")
        prev_index = index
        entity = graph["entities"][index]
        require(entity["id"] == edit["id"], f"wrong entity at source index {index}")
        require(sha256(compact(entity)) == edit["before_sha256"],
                f"entity precondition failed at index {index}")
        fields = edit["fields"]
        require(bool(fields) and set(fields).issubset(ENTITY_FIELDS.intersection(entity)),
                f"entity patch scope changed at index {index}")
        require(all(entity[key] != value for key, value in fields.items()),
                f"entity patch contains unchanged field at index {index}")
        entity.update(fields)
    additions = delta["entities_appended"]
    require([entity["id"] for entity in additions] == ADDED_IDS, "unexpected entity additions")
    graph["entities"].extend(additions)

    original = graph["relations"]
    splices = delta["relation_splices"]
    require(len(splices) == 22, "unexpected number of relation splices")
    require(sum(len(op["before"]) for op in splices) == 46
            and sum(len(op["after"]) for op in splices) == 39, "relation patch scope changed")
    result = []
    cursor = 0
    removed_ids, added_ids = set(), set()
    for op in splices:
        index = op["index"]
        expected = op["before"]
        new = op["after"]
        require(type(index) is int and cursor <= index <= len(original),
                "relation splices overlap or are out of source range")
        end = index + len(expected)
        require(end <= len(original) and compact(original[index:end]) == compact(expected),
                f"relation precondition failed at source index {index}")
        require(compact(expected) != compact(new), "relation splice is a no-op")
        result.extend(original[cursor:index])
        result.extend(new)
        cursor = end
        removed_ids.update(r["id"] for r in expected if "id" in r)
        added_ids.update(r["id"] for r in new if "id" in r)
    result.extend(original[cursor:])
    graph["relations"] = result

    # After-checks: exact legacy exceptions retained; no new homonym, ID loss,
    # dangling endpoint or duplicate triplet. Only named relation splices may
    # delete or introduce a relation ID. Historical entity order stays intact.
    require(graph["space"]["version"] == "v116", "wrong target graph version")
    after = integrity(graph, 2297, 20204)
    require(after["ids"] == before["ids"] + ADDED_IDS, "historical entity IDs or order changed")
    require(after["rel_ids"] == (before["rel_ids"] - removed_ids) | added_ids,
            "relation IDs changed outside explicit splices")
    require(after["dangling"] == before["dangling"], "dangling endpoints changed")
    require(after["duplicates"] == before["duplicates"], "duplicate triplets changed")
    require(not (after["homonyms"] - before["homonyms"]), "new same-name/type homonym")
    require(after["idless"] == 2146, "unexpected target count of ID-less relations")
    for key, digest in immutable.items():
        require(sha256(compact(graph[key])) == digest, f"historical collection changed: {key}")

    output = serialize(graph)
    require(sha256(output) == TARGET_SHA, "generated v116 SHA-256 differs from reviewed snapshot")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="replay and check without writing")
    parser.add_argument("--output", type=Path, default=TARGET,
                        help="write a new target file (default: canonical v116)")
    args = parser.parse_args()
    source_bytes = SOURCE.read_bytes()
    output = apply_revision(source_bytes, DELTA.read_bytes())
    # Re-check before writing, even though SOURCE was never opened for writing.
    require(SOURCE.read_bytes() == source_bytes, "source snapshot changed while applying revision")
    print("v115 -> v116: 127 existing entities edited, 4 appended; "
          "2,293 -> 2,297 entities; 20,211 -> 20,204 relations")
    print("Historical IDs/types/ops preserved; no new dangling endpoint, duplicate or homonym.")
    print(f"v116 SHA-256: {sha256(output)}")
    if args.dry_run:
        print("Dry run: no files written.")
        return
    target = args.output.resolve()
    require(target not in {SOURCE.resolve(), DELTA.resolve()}, "refusing to overwrite an input")
    if target.exists():
        require(target.read_bytes() == output, f"refusing to overwrite differing file: {target}")
        print(f"Already present and byte-identical: {target}")
        return
    try:
        # Exclusive creation prevents silently replacing an unrelated file.
        with target.open("xb") as file:
            file.write(output)
    except FileExistsError as error:
        raise ValueError(f"target was created concurrently: {target}") from error
    require(target.read_bytes() == output, "output verification failed")
    print(f"Created and verified: {target}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
