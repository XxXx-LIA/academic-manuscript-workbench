---
name: academic-docx-editing
description: Academic DOCX manuscript editing and document QA. Use when Codex is asked to create, revise, redline, comment on, format, inspect, or export .docx academic documents, theses, dissertations, journal manuscripts, reviewer response letters, grant documents, reference lists, tables, captions, appendices, or files requiring tracked changes, comments, Word styles, section formatting, or visual page verification.
---

# Academic DOCX Editing

## Required Tooling

Use the host's Documents capability when available. Use [scripts/docx_workbench.py](scripts/docx_workbench.py) for numbered native formulas and three-line tables. It runs locally on Python 3.10+ with lxml. Verify the output structure and render with an available local renderer.

## Specialized modes

- Manuscript typography, quick styles or exported PDF font substitutions: use [the workbench layout rules](../academic-manuscript-layout/references/manuscript-and-line-numbers.md). In new manuscripts without a supplied template, set Chinese body, caption and table text to 宋体 and Latin text and digits to Times New Roman. Use the layout guide for 10.5 pt body text, heading levels 1–3, centered figure paragraphs, and the distinct full-width vs. column equation tab stops. Keep heading fonts independently configurable. Do not restyle a manuscript during isolated formula or border edits.

- Journal cover or reviewer response letters: read [Letter design](references/letter-design.md); reuse the editable examples when their design is requested.

- Numbered Office Math inspection or replacement, including one fraction's denominator or numerator: read [Word equations](references/word-equations.md).
- Three-line table design in existing Word manuscripts: read [Three-line tables](references/three-line-tables.md). Follow the supplied journal template.

## Workflow

1. Clarify the editing mode: direct clean copy, tracked changes, comments only, formatting only, or combined editing.
2. Preserve academic structure, captions, cross-references, equations, tables, reference list, footnotes, endnotes, headers, page numbers, and section breaks.
3. Use Word styles instead of ad hoc formatting when possible.
4. For substantive edits, maintain authorial meaning and flag uncertain changes rather than guessing.
5. After modification, render the DOCX and check page layout, pagination, table overflow, heading hierarchy, figure/caption placement, comments, and tracked-change visibility.
6. Report what changed and any remaining issues that need author judgment.

## Academic Document Checks

- Title page, abstract, keywords, headings, captions, tables, figures, acknowledgments, funding, conflicts of interest, data availability, and ethics statements.
- Consistency of abbreviations, units, numbering, citation callouts, and reference ordering.
- Compliance with target journal or university template when provided.
- No accidental loss of comments, tracked changes, fields, equations, or embedded objects.

## Safety Rules

- Do not flatten tracked changes, accept/reject revisions, delete comments, or alter reference-manager fields unless the user asks.
- Do not fabricate citations or fill missing metadata from memory.
- If a document contains sensitive or unpublished research, avoid sending contents to external services unless explicitly requested and necessary.
