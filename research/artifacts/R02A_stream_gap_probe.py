#!/usr/bin/env python3
"""R02A deterministic source-coverage probe.

This is not a Classroom scraper. It is a tiny fixture showing why an academic
assistant must distinguish task recall from source coverage. The fixtures are
de-identified and model four source classes observed/researched for R02A.
"""
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class Item:
    key: str
    source: str
    actionable: bool
    text: str

ITEMS = (
    Item("formal", "coursework", True, "formal assignment"),
    Item("stream_only", "announcement", True, "actionable Stream-only instruction"),
    Item("material_milestone", "material", True, "milestone in posted material"),
    Item("late_correction", "comment", True, "teacher correction in comment"),
)

POLICIES = {
    "formal_only": {"coursework"},
    "api_complete_enumerables": {"coursework", "announcement", "material"},
    "hybrid_with_ui_comment_fallback": {"coursework", "announcement", "material", "comment"},
}

def scan(channels: Iterable[str]):
    seen = {x.key for x in ITEMS if x.source in channels}
    missed = {x.key for x in ITEMS if x.actionable and x.key not in seen}
    covered = {x.source for x in ITEMS if x.source in channels}
    expected = {x.source for x in ITEMS}
    unknown_channels = expected - covered
    return seen, missed, unknown_channels

def all_clear(channels: Iterable[str]) -> bool:
    _, missed, unknown = scan(channels)
    return not missed and not unknown

def main():
    assert scan(POLICIES["formal_only"])[1] == {
        "stream_only", "material_milestone", "late_correction"
    }
    assert scan(POLICIES["api_complete_enumerables"])[1] == {"late_correction"}
    assert not all_clear(POLICIES["api_complete_enumerables"])
    assert scan(POLICIES["hybrid_with_ui_comment_fallback"])[1] == set()
    assert all_clear(POLICIES["hybrid_with_ui_comment_fallback"])

    for name, channels in POLICIES.items():
        seen, missed, unknown = scan(channels)
        print(
            f"{name}: seen={sorted(seen)} missed={sorted(missed)} "
            f"unknown_channels={sorted(unknown)} all_clear={all_clear(channels)}"
        )
    print("R02A probe: 5 assertions passed")

if __name__ == "__main__":
    main()
