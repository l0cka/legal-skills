# No-code procedure: check Queensland legislation

Use this when the host cannot run code. It replaces the Queensland legislation
URL helper in [this skill](SKILL.md) with steps a person or a browsing tool
follows. A spreadsheet cannot stand in for this: reprint dates, currency and
commencement are live facts read from the official site.

Method: [point-in-time method](../../references/point-in-time-method.md).

## Steps

1. Search `legislation.qld.gov.au` and open the title page of the Act or
   subordinate legislation. Record the exact title, type, website identifier
   (for example `act-1954-003` or `sl-1999-0111`) and whether it sits in In
   force or Repealed.
2. For a historical date, open the Legislative history / timeline of reprints
   and pick the reprint covering the requested date. Cite a page only if you
   opened it.
3. Read the Status information, commencement details, endnotes and amendment
   history relevant to the requested provision.
4. Fill the record below only from pages actually opened. Write
   `not established` for any field not inspected.

## Record

| Field | Value | Page opened (URL) | Opened on |
| --- | --- | --- | --- |
| Official title and type | | | |
| Website identifier | | | |
| Current title status | | | |
| Reprint identifier and effective dates | | | |
| Commencement and amending legislation | | | |
| Currency flags | | | |

## Result

If nothing was opened, return `NOT VERIFIED` with the steps above and ask the
person to supply the official page text. Otherwise follow the skill's result
contract and say that the lookup was manual.
