# Changelog

## V1.1 — Flashcard integration repair (2026-12-21)
- Direct flashcard controls in Prelims List/Focus and submitted Daily Quiz/Mock Test review.
- Correct dataset lookup; removed broken DOM injection and added module-level concept card selection.
- Flashcard Centre opens without hiding the underlying page; card picker overlays recall reader.
- Original-question cards retain options; concurrent loads share a promise; save errors are reported.
- Academic datasets and Diagnostic V2 are unchanged.

## V1.0 — Polity Flashcard & Spaced-Repetition Engine (2026-12-21)
- Upgraded all 67 Polity recall modules in `data/recall/polity.json` (`schema_version: 2.1.0`) with generic further-reading guidance.
- Created `data/flashcards/polity.json` (724 Concept Intelligence Flashcards).
- Created `data/flashcards/polity-relationships.json` (133 adjacent-concept links).
- Created `data/flashcards/polity-question-mappings.json` (1,263 Polity questions mapped; 1,157 eligible question flashcards).
- Added universal client-side modules: `js/flashcard-scheduler.js`, `js/flashcard-engine.js`, `js/flashcard-ui.js`.
- Integrated Flashcard CSS and script tags into `index.html`.
- Added `FLASHCARD_ENGINE_README.md`, `POLITY_ACADEMIC_EXPANSION_REPORT.md`, `FLASHCARD_MAPPING_AUDIT.csv`, `FLASHCARD_ACADEMIC_SUBMISSION_GUIDE.md`, and `QA_REPORT.md`.
- Preserved Diagnostic V2 (`diagnostic.html`, `js/diagnostic-engine.js`, `js/diagnostic-plan.js`) untouched.

## V2 — Academic flashcard refinement and two-sided visual design
- Specific prompts across 724 concept cards, readable misconception corrections, focused comparisons and compact answers.
- Responsive card picker with per-card answer preview; full-size two-sided review with concealed answer and rating controls until flipped.
- Source references on card backs; academic content refreshed for saved concept cards without losing review history.
- No changes to other data files or Diagnostic V2.

## V3 — History & Culture flashcards
- Added 598 original concept cards across all 50 existing History & Culture microtopics, including Assam/Northeast history.
- Added module relationships and mappings for all 1,952 existing History PYQs; exclude 126 unsafe or unavailable original-answer cards.
- Generalised lazy loading and shared flashcard interface across Polity and History without changing Polity academic datasets or scheduler.
- Integrated History concept cards in Recall and PYQ flows, and labelled broad fallback recommendations.
- Included source-review CSV and academic report; no full source PDFs reproduced or shipped.

## V4 — Economics and Social Development flashcards
- Added 465 original Economics concept cards covering all 72 Economics modules, including Assam economic development.
- Mapped all 868 existing Economics PYQs, with 857 eligible original-question cards and 11 exclusions.
- Added Economics to independent dataset loading, shared two-sided review, saved-card refresh, question picker, and Economics recall dialog.
- Preserved Polity, History, Economics recall, original question bank and diagnostics datasets. Scheduler and visual CSS unchanged.
- Included card-level source-review CSV, academic report and two Economics automated test groups.

## V5 — Geography flashcards
- Added 467 original Geography concept cards covering all 38 microtopics, including 73 Assam/Northeast cards.
- Added Geography concept relationships and mappings for all 1,343 Geography PYQs, with 1,196 eligible original-question cards and 147 exclusions.
- Integrated Geography into the independent lazy loader, four shared question hooks, dedicated Geography Recall modal, shared two-sided review and saved-card refresh.
- Preserved prior Polity, History and Economics bank files, all question/recall data, scheduler, CSS and diagnostics.
- Included source-review CSV, academic report and two new Geography regression test groups.

## V5.1 — Diagnostic media optimisation
- Resized the owl emblem to 450 × 600 and encoded WebP with lossless compression at the resized resolution.
- Resized the examination preparation cartoon to 840 × 1120 and encoded high-quality WebP (quality 92).
- Preserved original display sizing, alt text and cartoon lazy loading; added intrinsic dimensions to reduce layout shifts.
- Removed the obsolete PNG and updated the diagnostic HTML reference.

## V6 Foundation Architecture (22 December 2026)
- Pulled five index style blocks into css/main.css.
- Split core classic scripts into ordered feature-specific declarations and initializers; retained two effective duplicate-function definitions only.
- Centralized browser storage and HTTP; V4 backup covers all known application keys, including diagnostic plans, recall, and flashcards.
- Added generated quick-recall catalogue and subject-specific lazy full-reader loads; added dataset version query and script retry tracking.
- Added persisted, subject-local Recycle Questions with independent reset and sort controls.
- Added shared question eligibility checks and mock exam settings, without altering source data or existing mock scoring.
- Added Cloudflare revalidation rules and draft Supabase schema, seed validator, architecture and academic submission documentation.
- All 40 original academic JSON files remain byte-identical. Optimized assets preserved.
