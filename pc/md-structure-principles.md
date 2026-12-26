Level: L2  Parent: CLAUDE.md#md-structure-principles

# Structure principles for md files

Five principles, each with a test you can run (user, 2026-11-28; 4 and 5 widened 2026-12-14).

Scope: creating, restructuring or reviewing durable documentation and instruction mds (guides, specs, rules, READMEs, CLAUDE.md-type files), one md or a set, and designing structures and operating rules (agent definitions, role splits, evaluation schemes). Not scratch notes, worker findings files, generated reports, or a one-sentence edit.

Language and precedence: CLAUDE.md (Language; Precedence).

## The five principles

| # | Principle | Meaning | Test |
|---|---|---|---|
| 1 | 상호배반성 (독립, mutual exclusivity) | Each fact, rule or topic has ONE owner place; others cite it. Parts of a division do not overlap | Any statement restated? Two sections answering the same case? |
| 2 | 완전성 (포괄, comprehensiveness) | The parts cover the whole scope. An edit loses no case | Every case has a home; after an edit, every removed sentence's content lives somewhere (name where) |
| 3 | 무모순성 (non-contradiction) | No two statements give different answers for one case; one term, one meaning; numbers agree | Rules touching the same case agree; terms and numbers identical across places |
| 4 | 위계 (hierarchy) | 1-3 applied along the levels (this is what 정합성 between levels means): (a) the upper rule covers and defines its lower rules (2 within the hierarchy); (b) a lower rule never breaks or empties the upper one (3 within the hierarchy); (c) members of one level keep one basis, one level of abstraction and equal standing (an extension of 1); (d) within one level the strongest member comes first, then in falling order of strength (user, 2026-12-14) | (a) each upper unit covers all its lower units; (b) each lower rule cites its parent and agrees with it; (c) per level: one basis, one kind and rank; (d) the strongest member first, the rest in falling order |
| 5 | 특수 규칙 금지 (no ad hoc rules) | (a) An exception is allowed only when it states a generalizable reason, its condition and its scope. (b) No rule added afterwards to let one particular member pass. (c) A few-shot example (a worked sample of a rule) always sits at the lowest level of the hierarchy, under the rule it illustrates; it is never a rule itself and never placed at or above the rule's level (user, 2026-12-15) | Each exception names its reason, condition and scope; no rule exists only to pass one case |

Known non-coherence, kept on purpose (user, 2026-12-14): 4 restates 1-3 along the levels, and 5 is logically a sub-condition of 4, yet both are listed as equals because that is efficient to apply. 5 exists to stop AI slop (rules bolted on to make one case pass). On a violation, fix the rule it came from and what depends on it, not just the wording.

## When writing or restructuring an md

1. Before writing text, state the purpose, the scope and the levels (what is upper, what is lower).
2. List the cases the document must handle (for 포괄); assign each fact or rule to one owner place (for 상호배반).
3. Write each rule once at its owner place; elsewhere write only a citation.
4. Give every lower unit its parent citation; choose one division basis per level and state it in one line if it is not obvious.
5. Before finishing, run the five tests on what you wrote.
6. When you delete, shorten, merge or move text, record in one line where its content now lives (포괄). If it lives nowhere, it was lost: restore it or state that it was dropped on purpose and why.

## When reviewing within one md

- Outline the headings. Per level: the division basis, the kind of the members, the order's reason. Mark levels where two bases are mixed.
- Find statements made twice (상호배반성), cases with no home (완전성), statements that disagree (무모순성), upper units that drop a lower one, lower rules that break their parent, mixed bases or unequal members (위계), and exceptions without reason, condition and scope or rules that pass one case (특수 규칙 금지).
- Tag each finding with one property and give file:line.

## When reviewing across mds

- Build a map: for each fact or rule, its owner file and the files that cite or restate it. Restated: keep one, cite from the others.
- Check gaps: a case that no file owns.
- Check consistency: the same term, number or rule across files; where two files can collide, which one wins.
- Check hierarchy: which file is upper, which lower; citations point upward only (pointers such as "see 31" are fine, judged by a person); every citation resolves to an existing section or id.
- If the project has check scripts for this (for example a hierarchy or coverage check), run them first and review what they cannot see.

## Reporting a review

Findings list in Korean (CLAUDE.md Language): property tag (상호배반성 / 완전성 / 무모순성 / 위계 / 특수 규칙 금지) · file:line · what is wrong · smallest fix. Order by how much each hurts a reader. Say what you did not check. Do not fix findings unless asked, or unless the project's own procedure says to; when you do fix, follow rule 6 above.

## Limits

- The tests are partly judgment. A script can find citations and duplicates by text; whether two sentences mean the same, or whether a case is truly uncovered, needs a reader.
- Do not add structure to a document that is short and has one purpose; the principles guard against rot in large or growing sets of mds.
