#!/usr/bin/env python3
"""NIN11 Open Coursework Bundle (OCB) migration prototype.

Read-only, zero-dependency prototype. It converts either:
  1) a synthetic/documented-API-shaped Canvas JSON snapshot, or
  2) an IMS Common Cartridge (.imscc/.zip or unpacked directory)
into a student-owned portable bundle.

It intentionally never writes back to an LMS and never fetches remote URLs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

FORMAT = "open-coursework-bundle"
VERSION = "0.1"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stable_id(provider: str, kind: str, source_id: str) -> str:
    digest = hashlib.sha256(f"{provider}:{kind}:{source_id}".encode()).hexdigest()[:24]
    return f"urn:ocb:{kind}:{digest}"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def escape_ics(text: str) -> str:
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def iso_to_ics(value: str) -> str:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    return dt.strftime("%Y%m%dT%H%M%SZ")


def write_bundle(out: Path, objects: list[dict[str, Any]], receipt: dict[str, Any], raw_files: list[Path]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    raw_dir = out / "raw"
    raw_dir.mkdir(exist_ok=True)

    inventory: dict[str, str] = {}
    for source in raw_files:
        target = raw_dir / source.name
        if source.resolve() != target.resolve():
            shutil.copy2(source, target)
        inventory[str(target.relative_to(out))] = sha256_bytes(target.read_bytes())

    (out / "objects.ndjson").write_text(
        "".join(json.dumps(o, ensure_ascii=False, sort_keys=True) + "\n" for o in objects),
        encoding="utf-8",
    )

    todos = [o for o in objects if o.get("type") == "assignment" and o.get("due_at")]
    ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//NIN11//OCB 0.1//EN"]
    for task in todos:
        ics += [
            "BEGIN:VTODO",
            f"UID:{task['id']}",
            f"SUMMARY:{escape_ics(task['title'])}",
            f"DUE:{iso_to_ics(task['due_at'])}",
            f"STATUS:{'COMPLETED' if task.get('status') == 'completed' else 'NEEDS-ACTION'}",
            "END:VTODO",
        ]
    ics += ["END:VCALENDAR", ""]
    (out / "calendar.ics").write_text("\r\n".join(ics), encoding="utf-8")

    manifest = {
        "format": FORMAT,
        "version": VERSION,
        "created_at": now_iso(),
        "object_count": len(objects),
        "identity": "provider-scoped; no global student identifier required",
        "integrity": {"algorithm": "sha256", "raw_inventory": inventory},
        "files": ["objects.ndjson", "calendar.ics", "migration-receipt.json", "raw/"],
    }
    (out / "bundle.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (out / "migration-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


def canvas_objects(data: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    provider = "canvas"
    course = data["course"]
    cid = stable_id(provider, "course", str(course["id"]))
    objects: list[dict[str, Any]] = [{
        "id": cid,
        "type": "course",
        "title": course["name"],
        "source": {"provider": provider, "id": str(course["id"])},
    }]
    remote_links = 0
    submissions = 0

    for assignment in data.get("assignments", []):
        aid = stable_id(provider, "assignment", str(assignment["id"]))
        submission = assignment.get("submission") or None
        status = "completed" if submission and submission.get("workflow_state") in {"submitted", "graded"} else "open"
        objects.append({
            "id": aid,
            "type": "assignment",
            "course": cid,
            "title": assignment["name"],
            "body_html": assignment.get("description", ""),
            "due_at": assignment.get("due_at"),
            "points_possible": assignment.get("points_possible"),
            "status": status,
            "source": {
                "provider": provider,
                "id": str(assignment["id"]),
                "url": assignment.get("html_url"),
            },
            "rights": {"redistribution": "unknown", "purpose": "personal-study"},
        })
        if assignment.get("html_url"):
            remote_links += 1
        if submission:
            submissions += 1
            attempt = str(submission.get("attempt", 1))
            sid = stable_id(provider, "submission", f"{assignment['id']}:{attempt}")
            objects.append({
                "id": sid,
                "type": "submission",
                "assignment": aid,
                "submitted_at": submission.get("submitted_at"),
                "score": submission.get("score"),
                "feedback": submission.get("comment"),
                "source": {"provider": provider, "id": f"{assignment['id']}:{attempt}"},
            })

    receipt = {
        "source": "canvas-json",
        "mode": "read-only snapshot",
        "imported": {"courses": 1, "assignments": len(data.get("assignments", [])), "submissions": submissions},
        "not_fetched": {"remote_links": remote_links},
        "losses": [],
        "warnings": ["Synthetic fixture/API-shaped input: this prototype does not claim Canvas account access."],
    }
    return objects, receipt


def localname(tag: str) -> str:
    return tag.split("}", 1)[-1]


def imscc_objects(source: Path):
    temp = None
    if source.is_dir():
        root_dir = source
        raw_files = [source / "imsmanifest.xml"]
    else:
        temp = tempfile.TemporaryDirectory(prefix="nin11-imscc-")
        root_dir = Path(temp.name)
        with zipfile.ZipFile(source) as zf:
            zf.extractall(root_dir)
        raw_files = [source]

    manifest_path = root_dir / "imsmanifest.xml"
    tree = ET.parse(manifest_path)
    root = tree.getroot()
    manifest_id = root.attrib.get("identifier", source.stem)
    cid = stable_id("imscc", "course", manifest_id)

    title = source.stem
    for elem in root.iter():
        if localname(elem.tag) == "title" and elem.text and elem.text.strip():
            title = elem.text.strip()
            break

    objects: list[dict[str, Any]] = [{
        "id": cid,
        "type": "course",
        "title": title,
        "source": {"provider": "imscc", "id": manifest_id},
    }]
    resources = 0
    web_links = 0
    for elem in root.iter():
        if localname(elem.tag) != "resource":
            continue
        rid = elem.attrib.get("identifier") or f"resource-{resources+1}"
        href = elem.attrib.get("href")
        rtype = elem.attrib.get("type", "unknown")
        objects.append({
            "id": stable_id("imscc", "resource", rid),
            "type": "resource",
            "course": cid,
            "title": rid,
            "media_type": rtype,
            "source": {"provider": "imscc", "id": rid, "href": href},
            "rights": {"redistribution": "unknown", "purpose": "personal-study"},
        })
        resources += 1
        if href and (href.startswith("http://") or href.startswith("https://")):
            web_links += 1

    receipt = {
        "source": "imscc",
        "mode": "read-only package",
        "imported": {"courses": 1, "resources": resources},
        "not_fetched": {"external_links": web_links},
        "losses": ["Student submissions, interaction history and personal grades are not represented by ordinary course-content Common Cartridge exports."],
        "warnings": ["This prototype preserves resource metadata and the raw package; it does not execute LTI links or assessments."],
    }
    return objects, receipt, raw_files, temp


def validate_bundle(out: Path) -> list[str]:
    errors: list[str] = []
    manifest = json.loads((out / "bundle.json").read_text(encoding="utf-8"))
    if manifest.get("format") != FORMAT:
        errors.append("wrong bundle format")
    objs = [json.loads(line) for line in (out / "objects.ndjson").read_text(encoding="utf-8").splitlines() if line]
    ids = [o["id"] for o in objs]
    if len(ids) != len(set(ids)):
        errors.append("duplicate object IDs")
    known = set(ids)
    for obj in objs:
        for relation in ("course", "assignment"):
            if relation in obj and obj[relation] not in known:
                errors.append(f"dangling relation {relation} -> {obj[relation]}")
    ics = (out / "calendar.ics").read_text(encoding="utf-8")
    for obj in objs:
        if obj.get("type") == "assignment" and obj.get("due_at") and obj["id"] not in ics:
            errors.append(f"due assignment absent from calendar: {obj['id']}")
    for rel, expected in manifest["integrity"]["raw_inventory"].items():
        actual = sha256_bytes((out / rel).read_bytes())
        if actual != expected:
            errors.append(f"raw hash mismatch: {rel}")
    return errors


def migrate(source: Path, out: Path, kind: str) -> None:
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite output directory: {out}")
    if kind == "canvas-json":
        data = json.loads(source.read_text(encoding="utf-8"))
        objects, receipt = canvas_objects(data)
        write_bundle(out, objects, receipt, [source])
    elif kind == "imscc":
        objects, receipt, raw_files, temp = imscc_objects(source)
        try:
            write_bundle(out, objects, receipt, raw_files)
        finally:
            if temp is not None:
                temp.cleanup()
    else:
        raise ValueError(kind)

    errors = validate_bundle(out)
    if errors:
        raise ValueError("Bundle validation failed: " + "; ".join(errors))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["canvas-json", "imscc"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        errors = validate_bundle(args.output)
        print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
        raise SystemExit(1 if errors else 0)
    migrate(args.source, args.output, args.kind)
    print(json.dumps({"valid": True, "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
