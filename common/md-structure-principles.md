Level: L2  Parent: {{entry}}#documents

# Six principles for Markdown documents

## Scope

Use this guide when writing, reorganizing or reviewing durable Markdown documents, including guides, specifications, rules, READMEs and instruction files such as {{entry}}. Assess how the text is organized and how documents relate to one another. The design of the system, roles or processes described in the text is outside this guide’s scope.

Exclude scratch notes, worker findings, generated reports and one-sentence edits. Keep short, single-purpose documents simple. Follow {{entry}} for language and precedence.

## Principles and tests

Apply each principle within each affected file (MD 내) and across related files (MD 간). For a standalone file, the cross-file tests do not apply.

| # | Principle | Rule | Within a file · MD 내 | Across files · MD 간 |
|---|---|---|---|---|
| 1 | 상호배반성 · Mutual exclusivity | Give each fact, rule or topic one authoritative home. Cite it elsewhere. Keep sibling responsibilities distinct. | Do two sections claim the same case or repeat a definition? | Can you identify a single source file for each item and distinguish citations from restatements? |
| 2 | 완전성 · Completeness | Cover every case in scope and preserve required content through edits. | Where does the file address each assigned case, including those affected by edits? | Does any case fall between the responsibilities of two files or disappear during a split or merge? |
| 3 | 무모순성 · Consistency | Give the same answer under the same conditions. Use each term consistently and keep equivalent values in agreement. | Do any passages give conflicting instructions, meanings or numbers? | Do related files agree on outcomes, terminology and values? Is precedence clear where scopes intersect? |
| 4 | 위계 · Hierarchy | Each parent defines and covers its children. Each child cites its parent and preserves the parent’s effect. Siblings share one basis of division, rank and level of abstraction. Order them from strongest to weakest. | Does each section fit its parent? Can you explain the grouping and order of its peers? | Does each subordinate file identify its governing document and stay within its scope? Do peer files follow the same grouping and ordering criteria? |
| 5 | 특수 규칙 금지 · No ad hoc rules | Never add a rule solely to make one case pass. State a generalizable reason, condition and scope for every exception. Place worked examples at the lowest level under their rule. Examples have no authority of their own. | Would the exception apply to another case under the same conditions? Is each example subordinate to its rule? | Would the same rationale hold for another file in the same circumstances? Does a sample file silently introduce a requirement? |
| 6 | 최소성 · Parsimony (Occam’s razor) | Among alternatives that meet the same requirements and satisfy 1–5, prefer the one requiring fewer assumptions, rules, layers and dependencies. | Can you remove or merge a passage, exception or heading without losing meaning, clarity or safeguards? | Can you combine files or shorten a reference chain without shifting complexity elsewhere? |

The overlap is deliberate. Principle 4 applies 1–3 across levels. Principle 5 isolates a specific hierarchy failure so reviewers can spot one-off fixes. Assess simplicity across the whole set. Shorter text can force readers to infer missing conditions or follow more links.

## Writing and revising

1. State the purpose, scope and hierarchy. List the cases to cover and assign each to a file and section.
2. Write each definition at its source. Identify the parent of each subordinate unit. State the basis for grouping siblings in one line if it is unclear.
3. For each deletion, cut, merge or move, record in one line where the original content now lives. Restore anything unaccounted for. For an intentional removal, identify what was dropped and why.
4. Run tests 1–5 at both applicable scales, then test 6. After simplifying, repeat the checks affected by the change.

## Reviewing

Run available project checks first. Inspect what they cannot establish. Scripts can flag repeated text and broken references. Judging equivalent meanings, missing cases and necessary distinctions requires reading in context.

- **Within each file**, outline the headings. At each level, identify the basis of division, the kind and rank of the members and the reason for their order. Flag mixed criteria.
- **Across files**, map each fact or rule to its source and the files that cite or repeat it. Include unassigned cases. Trace parent relationships and precedence. Citations of authority must point upward. Navigation links may point elsewhere. Check that every reference resolves to an existing section or identifier.

Use both maps as applicable to run all six tests. Report what you could not check.

## Reporting and corrections

Write findings in Korean, ordered by impact on the reader. For each finding, give the scope (MD 내 or MD 간), one primary Korean principle label from the table, file:line for each relevant location, the problem and the smallest effective fix.

Make corrections only when requested or required by project procedure. Correct the source rule and affected dependents, then follow the tracking and verification steps in “Writing and revising”.
