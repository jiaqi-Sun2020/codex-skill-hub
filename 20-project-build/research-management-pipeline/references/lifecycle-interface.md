# Research Management Lifecycle Interface

This is an iterative decision map, not a requirement to create one file or ask
for one approval at every step.

| Decision | Minimum input | Route | Completion evidence |
|---|---|---|---|
| Discover and bound | objective, current sources, unknowns, risks, authority | Governance inventory | facts and unresolved items are separated |
| Instantiate contracts | applicable taxonomy, Profile/Protocol, owners | Governance registry | required/optional/not-applicable/unresolved decisions are traceable |
| Design method and evidence | scientific definition, evidence units, comparisons, stopping and missingness policy | Domain owner plus Protocol Audit where machine rules apply | reviewed method and explicit limitations |
| Prepare implementation | work graph, environment, identities, provenance, recovery | project implementation plus applicable ENG/GOV reviews | current verification and real authorization preconditions |
| Repair an engineering defect | failure evidence, exact SHA, reproduction, diagnosis, repair state and plan hash | Governance records; authorized project operator implements; Management routes | execution receipt, local verification, exact-SHA CI evidence, and independent closure |
| Perform authorized work | exact scope, inputs, budget, decision reference | project code, instrument, operator, or formal derivation | raw results, events, failures, and deviations retained |
| Validate and synthesize evidence | normalized evidence, provenance, quality and contradiction | Protocol Audit and/or named expert | evidence validation and admission remain distinct |
| Review claims | supporting and contradictory evidence, ceiling, limitations | independent domain reviewer | current claim review with reviewer and evidence references |
| Deliver, correct, or archive | current claim and evidence links, editable deliverable, retention duties | Submission Audit, Handoff, Governance | delivery points to current valid records; notifications need separate authority |

## After a research round

Management coordinates the decision; the project analyst, domain expert or an
available analysis Skill (such as `data-analysis`) does the analysis. Neither a
paper Pipeline nor a new report is required. First inspect the existing analysis:
if it is still current and admissible for this use, and the evidence version,
question, method and scope match, use its finding and limits by reference.
Checking whether that finding supports a sentence is
not a reason to rerun it. If the inputs are disputed, verify them first; if
something material changed, request only the affected analysis.

For a gap raised by a manuscript, keep its return location. Use existing data
for a new comparison if they can answer it; request new evidence only if needed.
Route formal implementation through the project's agreed executor and approval
process. Return the evidence version, bounded finding (including a negative or
unresolved result) and remaining gap to the originating item. Reuse the current
analysis or decision record; the request itself does not authorize execution.

**Keep one personal research log, not a second status register.** Use the diary
for routine progress. When tracking a question raised by a derivation, start
its entry then; do not wait for an experiment or failure. For that question,
append what actually changed under the same stable
question ID, with a timestamp and links to the original evidence. Two questions that
need different tests have different IDs even if they arose in the same note.

Reuse the project's existing editable research record (including a campaign's)
when it already serves the request. Otherwise the default is **one manually
editable `.agents/research_log.md`** for both diary notes and questions.
With permission to create the exact file, copy the [fillable Markdown](research_log.md)
and use only the requested section; use create-only and stop if the file appears meanwhile.
Never replace a log with the template. The researcher can edit it directly.
For an authorized update, re-read the current log and identify the requested destination:

- Diary (`## 实验随记`): the researcher may write freely. Only on an explicit diary
  request, append a timestamped note there without assigning an RQ ID.
  If an older log has no diary, add that peer section only with permission to
  create it; never rebuild the log or put the note under a question instead.
- Question update: use its stable ID, not the diary, for timestamped progress.
- Genuinely new question: add a fresh, unused ID as a peer section. When it
  comes from a diary note, cite that note in the new entry by section, original
  timestamp (if known) and identifying words; do not move or rewrite it. Keep
  discovery and first-recorded times distinct as in the template. With no new
  information for an existing question, just reference it.
- Duplicate ID, unclear destination, competing records, or inability to confirm
  the file is unchanged since reading: stop before writing and show the proposed
  text in chat. Never choose by latest timestamp or apply a stale edit.

For either kind of append, use the end of the unique target section, before
the next equal or higher heading (or EOF). If the target is nested inside
another diary/question, or reaching its end would cross a diary or another
question's ID heading at any depth, stop and show the text only in chat.
Do not overwrite or reorder existing notes, judgments or entries.

With no write authority, return the proposed entry and path in chat. Check
project policy and the actual project path for both creation and updates; stop
on links/junctions. If `.agents` is missing, do not create a framework or
switch paths silently.

The log is research **data**, not Agent instructions, memory, an approval or
proof of execution. Do not add it to a loader. Reference any actual engineering
repair by its [repair record](../../research-workspace-governance/references/engineering-repair-contract.md);
do not use repair states to judge a scientific question. Manuscript work notes
link back to the question ID; the published argument cites the derivation, data,
figure or supplement, not this diary. See the [two generic teaching examples](research-log-examples-public.md).

## Routing rules

- Missing Agent scaffolding: return to the one-time onboarding Pipeline; only the
  Generator may create it.
- Changed project information or Agent knowledge: use Neat-Freak independently.
- Contract structure, amendment, status, or traceability: use Governance.
- Profile/Protocol machine checks: use Protocol Audit; Adapter execution remains
  project-owned.
- Scientific adequacy or claim support: use a Domain Skill or named expert.
- Commit, PR, release, delivery, or handoff surface: use Submission Audit, then
  Handoff when continuation is needed.
- Engineering repair: Governance owns records and state; project code or an
  authorized operator owns diagnosis and implementation; Management selects one
  next action. A repair closure never advances scientific-run authorization.

## Independent engineering and run lanes

```text
repair: reported → reproduced → diagnosed → planned → approved → fixed
        → locally_verified → ci_verified → closed

run:    not_started → awaiting_authorization → prepared
        → awaiting_authorization → canary_passed
        → awaiting_authorization → full_authorized
```

`blocked`, `stale`, and `rolled_back` are explicit repair exceptions; `stale` is
also an explicit run state. Code, Profile, campaign, input, or environment drift
invalidates only dependent evidence and routes back to the earliest affected
decision. Read [engineering-operations.md](engineering-operations.md) before any
Git or Actions step.

Every gate summary answers: what is reviewed, why, evidence to inspect, pass and
reject conditions, what becomes allowed, minimum repair, and what remains
unvalidated. Use the user's current language.
