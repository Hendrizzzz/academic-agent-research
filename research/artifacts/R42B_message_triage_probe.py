#!/usr/bin/env python3
"""R42B: deliberately tiny, synthetic teacher-message triage foil.
No credentials, personal records, browser automation, external packages or network.
The source-aware rules were written for these examples; NOT a validation of any model.
"""
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Note:
    id: str
    channel: str
    text: str
    expected: str  # "action", "review", "ignore": investigator-assigned synthetic truth

notes = [
    Note("F1", "classwork", "Upload lab report by Friday 23:59.", "action"),
    Note("F2", "classwork", "Answer question 4 by Nov 3.", "action"),
    Note("S1", "stream", "Write a one-page essay and send it by Oct 30.", "action"),
    Note("S2", "stream", "The exam has moved from Wednesday to Friday.", "action"),
    Note("S3", "stream", "Great work this week! See you Friday.", "ignore"),
    Note("S4", "stream", "No quiz Friday; the quiz is cancelled.", "action"),
    Note("S5", "stream", "Try the optional readings for November.", "ignore"),
    Note("P1", "pdf", "Proposal approval is required by Nov 6.", "action"),
    Note("P2", "pdf", "Watch this video on Friday if you'd like.", "ignore"),
    Note("C1", "comment", "For the report, you must include an AI disclosure.", "action"),
    Note("C2", "comment", "Thanks for sharing your file.", "ignore"),
    Note("S6", "stream", "Presentations start Oct 22; group order to follow.", "review"),
    Note("P3", "pdf_unreadable", "", "review"),
    Note("S7", "stream", "The course welcome party is on Friday.", "ignore"),
    Note("P4", "pdf", "Video length is 15 min here, 10 min in the guide.", "review"),
]
trigger = re.compile(r"\b(?:due|by|submit|send|upload|quiz|exam|report|proposal|Friday|November|Nov|Oct|moved|must|cancelled|presentations)\b", re.I)
action = re.compile(r"\b(?:due|by|submit|send|upload|moved|must|cancelled|required)\b", re.I)
review = re.compile(r"\b(?:to follow|unreadable|length is|conflict|inaccessible)\b", re.I)

def classify(note, mode):
    if mode == "cards":
        return "action" if note.channel == "classwork" else "ignore"
    if mode == "keyword":
        return "action" if trigger.search(note.text) else "ignore"
    if mode == "source-aware-rules":
        if note.channel == "pdf_unreadable" or review.search(note.text):
            return "review"
        if note.channel == "classwork" or action.search(note.text):
            return "action"
        return "ignore"
    raise ValueError(mode)

if __name__ == "__main__":
    for mode in ("cards", "keyword", "source-aware-rules"):
        output = {n.id: classify(n, mode) for n in notes}
        tp = sum(n.expected == "action" and output[n.id] == "action" for n in notes)
        fp = sum(n.expected != "action" and output[n.id] == "action" for n in notes)
        review_found = sum(n.expected == "review" and output[n.id] == "review" for n in notes)
        print(f"{mode}: actions={tp}/7; false-action-alerts={fp}; review-flagged={review_found}/3")
        assert len(output) == 15
