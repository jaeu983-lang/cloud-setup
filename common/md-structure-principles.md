Level: L2  Parent: {{entry}}#documents

# Six principles for documentation and structural design

## Scope

Apply these principles during creation, revision and review.

- **Markdown documents.** Check durable guides, specifications, rules, READMEs and instruction files such as {{entry}}. Exclude scratch notes, worker findings, generated reports and one-sentence edits that do not change meaning.
- **Structures and operating rules.** Examine both individual components and their relationships, including agent definitions, roles, responsibilities, authority, workflows, evaluation criteria and verification procedures. Apply the Markdown procedures only to the documents describing the design.

Follow {{entry}} for language and precedence. Avoid extra layers or procedures in simple designs or short, single-purpose files.

## Principles and tests

| # | Principle | Rule | Test |
|---|---|---|---|
| 1 | 상호배반성 · Mutual exclusivity | Draw clear boundaries between responsibilities under the same classification. Give each fact, rule or decision one authoritative source or final owner. | Who owns each case? Do overlapping tasks serve distinct purposes with separate accountability? |
| 2 | 완전성 · Completeness | Cover the entire stated scope. Assign every required case a place and a way to handle it. Preserve required content and behavior through changes. | What falls through the gaps? Can you account for every requirement after the change? |
| 3 | 무모순성 · Consistency | Keep definitions, values, conditions and decision criteria consistent. Resolve overlapping rules or authority through explicit precedence. | Under identical conditions, could two instructions require incompatible outcomes? Which rule or authority governs? |
| 4 | 위계 · Hierarchy | Each parent defines and covers its children. Each child preserves its parent’s intent and effect. Siblings share a basis of division, level of abstraction and rank. Where strength differs, order the strongest first and the rest in descending order. | Does each child respect its parent? Can you justify each grouping and order? |
| 5 | 특수 규칙 금지 · No ad hoc rules | Never add a rule or component solely to make one case pass. Give each exception a generalizable reason, an explicit condition and a limited scope. Worked examples belong at the lowest level under their rule and carry no authority of their own. | Would the same rationale apply to another case under equivalent conditions? Is any example acting as a rule? |
| 6 | 최소성 · Parsimony (Occam’s razor) | Among alternatives that meet the same requirements and satisfy 1–5, prefer the one that needs the fewest assumptions, rules, components, layers and dependencies overall. | Can the existing arrangement meet the need? What can you remove or combine without shifting complexity elsewhere? |

The overlap is deliberate. Principle 4 applies 1–3 across levels. Principle 5 singles out one-off fixes for independent review.

Apply 6 last. Preserve necessary information, behavior, accountability, independent checks and safeguards. After simplifying, repeat the affected tests.

## Applying the principles to Markdown

### Writing and revising

1. State the purpose, scope and hierarchy. List the required cases and assign each to a file and section.
2. Define each item once at its source and cite it elsewhere. Identify the parent of every subordinate section or file. If the basis for grouping siblings is unclear, state it in one line.
3. For each deletion, cut, merge or move, record in one line where the original content now lives. Restore anything unaccounted for. For an intentional removal, identify what was dropped and why.
4. Run the checks below before finishing.

### Reviewing within and across files

Outline each file’s headings. Across related files, map definitions, citations and repetitions, including gaps in ownership. Skip the last column for standalone files.

| Principle | Within a file · MD 내 | Across files · MD 간 |
|---|---|---|
| 1 | Find duplicate definitions and sections claiming the same case. | Distinguish references to a single source from competing definitions. |
| 2 | Locate each assigned case after edits. | Trace cases across file boundaries, especially after splits and merges. |
| 3 | Compare instructions, terms and values in related passages. | Compare outcomes under matching conditions and verify precedence. |
| 4 | Check parent sections, peer groups, abstraction levels and ordering. | Trace parent links and peer groupings. Authority citations must point upward. Navigation links may point elsewhere. Verify every reference target. |
| 5 | Check exception criteria and the placement of examples. | Look for exceptions tailored to one file or requirements introduced only in sample files. |
| 6 | Check for redundant text and headings. | Check for needless files and reference chains. |

## Review and reporting

Run available project checks first. Inspect meaning, coverage and necessity manually where scripts cannot decide.

Report findings to the user in Korean, ordered by impact. A delegated worker uses the language its brief sets. For each finding, identify the subject and scope (MD 내, MD 간, or the design components and relationships involved), one primary Korean principle label, the relevant file:line locations or components, the problem and the smallest effective fix. State what you could not check.

Fix the root cause and affected dependents only when asked or required by project procedure. For edits, follow “Writing and revising”.
