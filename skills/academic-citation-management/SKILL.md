---
name: academic-citation-management
description: Academic citation and bibliography management. Use when Codex is asked to create, clean, verify, convert, format, or audit citations, in-text citations, footnotes, endnotes, reference lists, BibTeX, RIS, CSL-JSON, DOI metadata, citation styles such as APA, MLA, Chicago, IEEE, Vancouver, Nature, Harvard, GB/T 7714, or journal-specific reference requirements.
---

# Academic Citation Management

## Citation Workflow

1. Identify the required citation style and version. If the style is journal-specific or may have changed, verify current instructions.
2. Gather source metadata from reliable records: DOI, publisher page, Crossref, PubMed, arXiv, library catalog, or the user's reference manager export.
3. Normalize author names, year, title capitalization, journal/conference name, volume, issue, pages or article number, DOI, URL, and access date when required.
4. Generate both in-text citations and bibliography entries when needed.
5. Check consistency between citations in the text and references in the bibliography.

## Integrity Rules

- Do not invent missing metadata. Use placeholders such as `[missing DOI]`, `[page range needed]`, or `[verify publisher]`.
- Do not silently change source identity when metadata conflicts. Report the conflict and choose the most authoritative record.
- Keep citation style conventions precise: punctuation, italics markers, author truncation, title case/sentence case, DOI formatting, and ordering.
- For legal, archival, classical, or non-English sources, ask for the target convention if ambiguous.

## Useful Outputs

- Cleaned reference list in the requested style.
- Citation audit: missing in-text citations, uncited references, duplicates, inconsistent years, broken DOI/URL fields.
- BibTeX/RIS/CSL-JSON conversion with warnings for missing fields.
- Journal-specific checklist for reference formatting.

## Verification Preference

When exact metadata matters, browse or query authoritative records. Prefer DOI and publisher metadata over copied citations from PDFs or web snippets.

