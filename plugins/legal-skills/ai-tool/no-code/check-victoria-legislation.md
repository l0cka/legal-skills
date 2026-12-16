# No-code procedure: check Victoria legislation

Use this when the host cannot run code. It replaces the Victorian legislation
URL helper in [this skill](SKILL.md) with steps a person or a browsing tool
follows. A spreadsheet cannot stand in for this: currency, authorised version
numbers and commencement are live facts read from the official site.

Method: [point-in-time method](../../references/point-in-time-method.md).

## Steps

1. Search `legislation.vic.gov.au` and open the title page of the Act or
   statutory rule. Record the exact title, type (`Act` or `statutory rule`),
   present status (`In force` or `Repealed`) and URL slug.
2. Open the Version history tab and select the authorised version covering the
   requested date. Record its authorised version number and effective date
   range. Cite a page only if you opened it.
3. Read the status, commencement, amendment and currency notes relevant to the
   requested provision.
4. Fill the record below only from pages actually opened. Write
   `not established` for any field not inspected.

## Record

| Field | Value | Page opened (URL) | Opened on |
| --- | --- | --- | --- |
| Official title and type | | | |
| Current title status | | | |
| Authorised version number and effective dates | | | |
| Commencement and amending legislation | | | |
| Currency flags | | | |

## Result

If nothing was opened, return `NOT VERIFIED` with the steps above and ask the
person to supply the official page text. Otherwise follow the skill's result
contract and say that the lookup was manual.
