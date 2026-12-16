# No-code procedure: build evidence chronology

Use this when the host cannot run code. It replaces the offline PDF, Word,
companion Excel and visual preview helpers in [this skill](SKILL.md) with the
host's native document tools or a lawyer-populated Word template.

## Steps

1. Read supplied PDFs and matter documents using the host's native document
   reader, then complete steps 1 to 4 of [this skill](SKILL.md) to build the
   source review table, event candidates, conflict register and evidence gaps.
2. Export the chronology through the host's native `.docx` creation feature,
   or paste the structured tables into the firm's approved Word chronology
   template using landscape A4 layout with repeating table headings and
   `DRAFT - HUMAN REVIEW REQUIRED` headers. If a companion Excel schedule is
   also requested, export it separately alongside (never in place of) the
   `.docx`.
3. Inspect the generated `.docx` pages manually in Word or the host's document
   preview, or record that visual inspection was unavailable. If the host
   cannot produce a valid `.docx`, return `NOT READY` and state that Word file
   creation is unavailable in this environment; never substitute Markdown or
   prose as a finished `.docx` chronology.
