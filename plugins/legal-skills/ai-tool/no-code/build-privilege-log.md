# No-code procedure: build privilege log

Use this when the host cannot run code. It replaces the offline PDF, Word,
companion Excel and visual preview helpers in [this skill](SKILL.md) with the
host's native document tools or a court-prescribed / firm Word template.

## Steps

1. Read supplied PDFs and matter documents using the host's native document
   reader, then complete steps 1 to 3 of [this skill](SKILL.md) to record
   candidate bases, supporting and adverse facts, part-privilege items and
   waiver flags.
2. Export the log through the host's native `.docx` creation feature, or
   populate the firm's approved privilege-log template with repeating table
   headings, `candidate` labels and `DRAFT - HUMAN REVIEW REQUIRED` headers. If
   a companion Excel schedule is also requested, export it separately alongside
   (never in place of) the `.docx`.
3. Inspect the generated `.docx` pages manually in Word or the host's document
   preview, or record that visual inspection was unavailable. If the host
   cannot produce a valid `.docx`, return `NOT READY`; never substitute
   Markdown or prose for the required `.docx` privilege log.
