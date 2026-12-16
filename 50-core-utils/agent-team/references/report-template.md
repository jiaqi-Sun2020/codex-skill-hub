# One analysis report

Use the user's language. Lead with what the user can decide and the most
important limitation. Merge short sections; omit empty ones. Do not concatenate
worker replies. Always include execution evidence for a run.

1. **Answer and scope.** State the question, criteria, material versions,
   exclusions and what is still unknown. Flag partial or unverifiable execution
   here, even if a particular conclusion is well supported.
2. **Reasoning and evidence.** Explain the necessary conditions and how the
   evidence bears on them. For each decision-changing claim give its ID,
   bounded conclusion, source locators, strongest counterevidence, ruling
   and reason. Distinguish original evidence from interpretations.
3. **Alternatives and review.** Compare benefits, costs, failure conditions
   and the simplest sufficient option. Summarize what the challenges changed,
   which were rejected and why, and what dissent remains. Do not suppress
   an inconvenient result to make the recommendation cleaner.
4. **Recommendation.** Give the smallest next action, how to check it and
   what would change the decision. Proposals are not execution or approval.
5. **Sources.** Place verifiable references beside the claims or use one
   compact source key. Identify unavailable sources and unperformed checks.
6. **Execution summary.** State requested participants including A00, distinct
   workers created, completed, failed, pending/unknown, usable returns,
   actual batches, observed peak concurrency (unknown if unavailable) and
   reviews performed. Disclose role substitutions and context limitations.
   Include a compact mapping, grouped only if every association remains clear:

   | Role | Host thread reference | Batch | Outcome and contribution |
   |---|---|---|---|
   | Assigned ID | Actual run reference | Actual batch | Status; claim, objection or draft checked |

## Reconcile before sending

Count distinct host identities for this run only. Never count the primary
as a worker, reused threads twice, or failed launches as participants.
Separate launch failures from failures after creation. Completed, failed
(including cancelled), and pending/unknown must sum to created workers.
Usable returns are a subset of completed workers. Report missing roles.

Use **Complete** only if every requested worker has a distinct traceable
identity, a completed assignment and a usable return, and the agreed reviews
ran on the delivered claims. For the full roster this requires 19 workers
plus A00. Use **Partial** for known shortfalls, including a missing recheck
after a material revision, or **Unverified** for inadequate execution evidence;
never estimate missing counts from role names. If dispatch was blocked before
launch, report **Not run** instead of issuing a team report.

Execution coverage and the strength of a claim are separate judgments.
Even a complete run can conclude that evidence is insufficient.
