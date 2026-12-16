# Adding a skill

Every skill ships in the single `legal-skills` plugin. See
[architecture.md](architecture.md) for the layout and vocabulary.

## 1. Define the workflow

Record the skill name, intended users, legal task, jurisdiction,
authoritative sources, expected output, known limitations, and required human
review. Decide whether any connector or write action is necessary; neither
ships without documented permissions and approval boundaries. Pick the
practice area it belongs to, or define a new one (step 3).

## 2. Create the skill package

```text
plugins/legal-skills/skills/<skill-name>/
├── SKILL.md
├── agents/openai.yaml    # required
├── references/           # optional, skill-specific
├── scripts/              # optional
└── assets/               # optional
```

Shared material several skills use goes in `plugins/legal-skills/references/`
and is linked as `../../references/<file>.md`. Before adding a reference,
check that another area does not already own it; link the owner rather than
copying.

Names use lowercase words separated by hyphens and must be unique across the
plugin. Each `SKILL.md` needs frontmatter whose `name` matches its directory
and a non-empty `description` of at most 260 characters. Every skill's
description is listed to the agent at once, and hosts drop or shorten
descriptions past a budget (Claude Code allows 1% of the context window,
Codex 2%), so a dropped description stops the skill triggering. Write each
description to one pattern:

1. Trigger words first: what the user has or asks for (incident, facts,
   contract, draft, argument).
2. One "Use when" or "Use for" clause naming the situation.
3. A routing exclusion naming the confusable neighbour: "For X use
   `$other-skill`." Name the nearest neighbour, including across practice
   areas.
4. The "Never ..." safety sentence, where the skill has one. The body must
   hold the same rule.

When all four do not fit, keep the "Never" sentence and tighten the other
wording; if the first three still do not fit, list the skill in the pull
request. Put the full scope, including every neighbouring skill to use instead,
in a `## Scope` section at the top of the body, and mirror each routing
pointer there. The validator also fails when all descriptions together pass
26,000 characters. Name another skill in the text as `` `$skill-name` ``; a
test fails when the named skill does not exist.

Each skill also needs `agents/openai.yaml`, the ChatGPT Work interface file.
Without it the skill is invisible in ChatGPT Work. It has three required keys:

```yaml
interface:
  display_name: "Check NSW Legislation"
  short_description: "Verify NSW legislation at a date"
  default_prompt: "Use $check-nsw-legislation to verify this NSW law and identify the applicable version."
```

## 3. Register the skill in its practice area

Add the skill name to its area's `skills` list in
`plugins/legal-skills/catalog.json`. A new area needs an entry with `id`,
`displayName`, `shortDescription`, `lawCheckedOn` and `skills`, and a guide
at `plugins/legal-skills/areas/<id>/README.md` covering scope and sources,
reuse of other areas, permissions and validation.

If the area ships a `references/<domain>-source-and-control-method.md`
document, declare it on the area as `methodDocument` together with
`evidenceStates`, and follow
[source-and-control-method-core.md](source-and-control-method-core.md). The
evidence-states block is stamped by the generator.

Change the plugin-level presentation metadata in `catalog.json` or the
manifest keywords only when the new skill changes what the plugin offers.

## 4. Record provenance

Add one sentence for the skill to `skills.json` `sources`, recording where
the workflow came from:

```json
"<skill-name>": "Original workflow based on the official ... sources."
```

Only a human writes this sentence. Validation fails until every shipped
skill has one, rejects `TODO` or `TBD` placeholders, and fails when
`skills.json` names a skill that does not exist.

## 5. Add evals and tests

Add synthetic evals at `evals/legal-skills/<area>-<case>/case.yaml`
covering the core deliverable and decisive missing-input or
unsupported-approval cases. Keep each case in that one file, with the prompt
under `execution.prompt` and the graders inline under `graders:`. Evals sit
outside `plugins/legal-skills/` so the shipped plugin stays well below the
plugin directory's 512-file manual-review threshold; use
`scripts/run_plugin_evals.py` to stage and run them with `claude plugin eval`. Copy an existing case as a template. Never use client or matter data. Add the skill to its area's entry in
`tests/test_plugin_structure.py`, and put legal invariants in the area's test
file (`tests/test_<area>.py`, using `tests/layout.py`).

## 6. Generate and validate

```bash
python3 scripts/generate_registry.py
python3 scripts/validate_repository.py
python3 scripts/generate_registry.py --check
python3 -m unittest discover -s tests
git diff --check
```

The generator rewrites the three marketplace catalogs, the Codex and Cursor
wrappers, the
README badges, counts, area tables and install blocks, method-document
evidence states, and the router's skill map. Never edit those by hand.

Update `CHANGELOG.md` under **Unreleased**, then test a clean installation
in Claude Cowork and ChatGPT Work before describing the change as released.

## Structural and behavioural checks

`tests/test_plugin_structure.py` pins each area's exact skill set so
directory-derived generation cannot hide an accidental deletion. Its table
also records result vocabularies, required references and shared-method
invariants. `every_skill_mentions` lists text that must occur in every skill
in that area. `statuses: ()` skips the shared result-vocabulary check because
the area uses family-specific vocabularies checked in its own test file.

Every source-and-control method must carry the invariant sentences documented
in [source-and-control-method-core.md](source-and-control-method-core.md),
with whitespace normalised by the structural check. Fixture success
demonstrates the tested package contract; live model evals and client
installation checks are separate.
