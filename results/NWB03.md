---
id: NWB03
status: done
investigated_at: 2026-10-25
---

# NWB03 — Read-only social course references

## Decision summary

**Bottom line.** Do **not** build a Facebook/YouTube background crawler for a zero-spend student assistant. Start with a **source-linked, student-triggered media inbox**: open the teacher-provided post/video in the native app, capture permitted transcript text or a small set of pertinent frames, and record *what was actually read*. A local assistant can extract candidate tasks from those artifacts, but must distinguish teacher-issued requirements from third-party explanations, comments, and its own inference. Unchecked audio, visual slides, linked pages, and replies remain explicitly **unreviewed**, not “no assignment.” A browser overlay that works on material the student deliberately selects is a better experiment than continuous social monitoring; do not deploy automated collection against platform restrictions.

**Verified evidence.** YouTube documents a native **Show transcript** view when captions exist, but warns that automatic captions may be wrong or absent. Its Data API `captions.list` gives metadata, **not transcript text**, and `captions.download` requires permission to **edit** the video: an ordinary student's API key is not a transcript pipeline [1–4]. Meta's Groups API was removed across versions on **April 22, 2024**; public Page access is a distinct, review-gated capability. Meta says unapproved automated Facebook collection violates its terms [5–7]. W3C distinguishes audio captions from descriptions of on-screen text: a narrated lesson's slides can carry a deadline the transcript misses [8]. Open-source `whisper.cpp` supports local CPU transcription of media **lawfully obtained for processing**, but cannot confer downloading or platform access rights [9–10]. `yt-dlp` offers subtitle-only extraction technically, not a blanket permission to use it [11].

**Student-specific consequence.** The original private 359-line Classroom reconnaissance was read. It documents one task only in Stream prose, future milestones in PDF instructions, status disagreements, and a browser-viewable Drive file unavailable through the connector. It says **no social post was opened**. Therefore social retrieval is an *untested gap*, not a demonstrated cause of missed assignments. Transferable implication: an unavailable Facebook caption or linked video must create a visible evidence gap, just as an inaccessible PDF should—not an invented summary.

**Competing alternatives.** (A) **No-build:** native YouTube transcript and Facebook viewing plus a bookmarked/local note with timestamps; ask instructors to mirror actionable requirements in the official LMS. Lowest maintenance, incomplete automatic detection. (B) **Opt-in local clipper:** user initiates a capture; local analysis emits claim-level source receipts, with optional visual review. Best next prototype. (C) **Official APIs/teacher-provided files:** preferable for institution/creator-approved access, but Facebook private groups and other people's YouTube caption downloads are not solved by generic OAuth. Avoid always-on Facebook scraping and automatic social actions.

**What we didn't ask.** Are teachers actually using Facebook as a requirement authority or only for optional references? How often are instructions **on screen but unspoken**, amended in a pinned comment, or copied from a linked document? Does a teacher permit recording/transcription, and would a text mirror solve the problem more effectively?

**What would change my recommendation.** Demonstrated repeated, consented misses of mandatory social-only instructions; platform-approved API privileges; or an institution-supplied accessible transcript/feed would justify expanding automation. Conversely, if student-triggered clips rarely reveal formal work, retire this module.

**Next falsifiable experiment.** On **12 synthetic/creator-authorized posts** balanced across Facebook/YouTube, spoken-only, screen-only, missing captions, and changed comments, compare native human review, transcript-only, and transcript-plus-selected-frames. Blind-score mandatory-claim recall, false tasks, citation timecode correctness, restricted-source handling, and setup minutes. Stop if the clipper adds effort without catching otherwise-missed requirements. No live-account or media-extraction results are claimed here. See [protocol](../research/artifacts/NWB03_MEDIA_PROTOCOL.md) and the [seven passing synthetic privacy tests](../research/artifacts/NWB03_privacy_boundary_test.py).

## References (accessed 2026-10-25)

1. [YouTube Help — View video transcripts](https://support.google.com/youtube/answer/15930243).
2. [YouTube Help — Use automatic captioning](https://support.google.com/youtube/answer/6373554).
3. [YouTube Data API — captions.list](https://developers.google.com/youtube/data/reference/rest/v3/captions/list).
4. [YouTube Data API — captions.download](https://developers.google.com/youtube/data/reference/rest/v3/captions/download).
5. [Meta Graph API v19.0 changelog — Groups API sunset](https://developers.facebook.com/docs/graph-api/changelog/version19.0/).
6. [Meta — Page Public Content Access](https://developers.facebook.com/docs/features-reference/page-public-content-access/).
7. [Meta — How We Combat Scraping (2021)](https://about.fb.com/news/2021/04/how-we-combat-scraping/).
8. [W3C WCAG — Audio Description (Prerecorded)](https://www.w3.org/WAI/WCAG22/Understanding/audio-description-prerecorded).
9. [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp).
10. [YouTube Terms of Service](https://www.youtube.com/t/terms).
11. [yt-dlp documented subtitle options](https://github.com/yt-dlp/yt-dlp#subtitle-options).
12. [RNID — How to use video captions on Facebook](https://rnid.org.uk/information-and-support/technology-and-products/social-media-captions/facebook/) (caption availability and controls can vary).
13. Original private source: `context/CLASSROOM_RECONNAISSANCE.md` (read 2026-10-25; intentionally no private URLs/identities reproduced).

**Evidence status:** documentary/public-source review and de-identified analysis of the supplied private original; local **synthetic-only** policy test. No YouTube/Facebook video or account was opened, interviewed, downloaded, transcribed or scraped as part of NWB03.
