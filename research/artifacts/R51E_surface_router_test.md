# R51E surface-routing falsification record

**Executed:** 2026-10-25  
**Method:** local synthetic policy test; no school system was modified.

## Baseline fixture classes

The routing policy was exercised against eight de-identified cases derived from the investigation:

1. obligation discovered only outside a formal task card and carrying integrity restrictions;
2. one-uploader group work with ambiguous current ownership;
3. external form with no destination read-back receipt;
4. conflicting high-level and detail-level status;
5. teacher/comment date change;
6. stable prepared low-risk action with receipt support;
7. source change after a phone-eligible action was prepared;
8. long-context research work already in progress.

Expected surfaces were `desktop_review`, `phone_notice`, `phone_decision`, `desktop_continue`, or silence.

## Executed result

```text
baseline_cases=8
baseline_failures=0
exhaustive_states=4096
phone_decision_states=8
unsafe_phone_decisions=0
```

The exhaustive run enumerated all Boolean combinations of twelve policy inputs: human decision, urgency, source conflict, coverage debt, group-ownership ambiguity, external destination, integrity restriction, large context, action prepared, receipt capability, source changed since preparation, and work in progress.

A phone decision was defined as unsafe if any of the following was true: source conflict; coverage debt; group ambiguity; integrity restriction; changed source; large context; external destination without receipt; or absence of a human decision, prepared action, or receipt capability. No enumerated phone-decision state violated that invariant.

## What this falsifies—and what it does not

The fixture falsifies a naive rule such as “if a human decision remains, send it to the phone”: several observed classes would then become unsafe or misleading mobile actions. It does **not** validate human comprehension, cryptographic binding, network behavior, notification delivery, or any real LMS write. Those require the controlled study specified in the R51E report.
