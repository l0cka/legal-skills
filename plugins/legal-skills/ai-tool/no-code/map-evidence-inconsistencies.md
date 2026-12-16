# No-code procedure: map evidence inconsistencies

Use this when the host cannot run code. It replaces the offline PDF, Word,
companion Excel and visual preview helpers in [this skill](SKILL.md) with the
host's native document tools or a firm Word template.

## Steps

1. Read supplied PDFs and matter documents using the host's native document
   reader, then complete steps 1 to 4 of [this skill](SKILL.md) to build the
   fact-by-source matrix, divergence register, corroboration register and
   silences/gaps.
2. Export the map through the host's native `.docx` creation feature, or
   populate a landscape A4 Word template with repeating table headings and
   `DRAFT - HUMAN REVIEW REQUIRED` headers. If a companion Excel schedule is
   also requested, export it separately alongside (never in place of) the
   `.docx`.
3. Inspect the generated `.docx` pages manually in Word or the host's document
   preview, or record that visual inspection was unavailable. If the host
   cannot produce a valid `.docx`, return `NOT READY`; never substitute
   Markdown or prose for the required `.docx` map.
