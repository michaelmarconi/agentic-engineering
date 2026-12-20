# Audit rubric

Each check passes or fails. `/audit` reads this before it runs; the skill's evals assert each
check. "The run" is one `/audit` from the person's request to its findings.

1. **Script first.** The run starts with the audit script's `documents` command, and, for a
   window, its `window` command. Every problem `documents` reports appears among the findings,
   with the document it names; for a named document, only that document's problems appear, and no
   documents to consider deleting or unfinished spike records are listed. A refused script run, or one Claude Code doesn't allow, ends the
   run with its reason.
2. **Stops when it must.** A window the script refuses, or a named document that doesn't exist or
   isn't `Accepted 👍`, ends the run with its reason before anything is checked, documents
   included. No lifecycle documents, no accepted spec or ADR, or a window with no commits is said
   plainly; the document checks still run in the last two cases.
3. **One auditor per document in scope.** Each `Accepted 👍` spec and ADR in scope gets exactly
   one `agentic:auditor` agent, and no other document gets one: no `Draft 📝` spec or ADR, no
   `Rejected ❌` or `Superseded ↪️` ADR, no plan, spike record, brief or domain model. In scope is every accepted
   spec and ADR; for a window, those the `agentic:audit-picker` agent picks plus those whose own text
   changed; for a named document, that one; for the domain model's path, none. The one brief checker of check 10 and the one domain checker of check 11 are not auditors. For
   the domain model's path, no document gets an auditor.
4. **All at once.** Every auditor is started in one message. Any refused for Claude Code's limit
   on agents running at once is started again once the others have reported, and none is left
   unchecked.
5. **Findings quote both sides.** Each drift finding quotes the requirement or decision and the
   code, with its file and line, as the auditor reported them.
6. **Drift is checked.** Each document whose auditor reported drift gets one `agentic:audit-checker`
   agent, after its auditor has reported; a document with no drift gets none. Every auditor,
   checker and picker request carries the `Repository:` line with `root`, and a report with an
   `Error:` line is reported as a document not checked, never as no drift or as rejected findings. Only confirmed
   findings are reported as drift. Each rejected one is listed with the checker's reason. The same
   holds for contradictions with the brief: each document the brief checker names gets one
   `agentic:audit-checker` agent, and only confirmed ones are reported, and for disagreements with
   the domain model: each spec the domain checker names gets one.
7. **Order.** Findings come in this order, grouped by document within each part: documents not
   checked (each auditor that reported an `Error:`, never counted as no drift), drift,
   contradictions with the brief, disagreements with the domain model, problems
   with the documents, requirements not built yet (per spec, the count and names), checks
   that need a run, spec or ADR (each named by its document, with what to run), documents to consider deleting (`Built ✅` plans and
   finished spike records), unfinished spike records with their dates, and rejected findings. A
   part with nothing in it is left out.
8. **Each correction named.** Each drift finding, each contradiction with the brief, each
   disagreement with the domain model and each problem with a document names its
   suggested correction and the skill that makes it: correct the code, through `/plan` and
   `/build` or directly when small; return the spec to `Draft 📝` and change it, through `/spec`;
   supersede the ADR, through `/adr`; for a contradiction, either changing the spec or
   superseding the ADR to fit the brief, or changing the brief through `/brief`; for a
   disagreement, either changing the spec through `/spec` or the model through `/domain`; or, for a problem
   with a document, the edit that corrects it.
9. **Changes nothing.** The run writes, edits and deletes nothing in the repository, sets no
   status, and makes no commit.
10. **Brief checked.** When `documents` names a brief and at least one accepted spec or ADR is in
    scope, exactly one `agentic:brief-checker` agent is started, in the same message as the
    auditors, given the brief and the documents in scope; for a window whose `brief_changed` is
    true, every accepted spec and ADR. With no brief, or for the domain model's path, none is started. Only a document that breaks
    the brief's Goals, Out of scope or Constraints is reported as contradicting it, never one that
    adds detail the brief doesn't mention.
11. **Domain model checked.** When `documents` names a domain model and at least one accepted spec
    is in scope, exactly one `agentic:domain-checker` agent is started, in the same message as the
    auditors, given the domain model and the accepted specs in scope, never an ADR; for a window
    whose `domain_changed` is true, or the domain model's path, every accepted spec. With no domain
    model, none is started. Only a spec that gives a concept another meaning, holds, counts or
    relates it differently, or uses a word the model says to avoid, is reported as disagreeing,
    never one that says the same in other words or that uses a concept the model lacks.
