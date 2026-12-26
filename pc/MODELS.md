Level: L2  Parent: CLAUDE.md#precedence

# Model assignment

Owner of every model name and effort level. Other files cite roles, not models. When each role is called: CLAUDE.md Delegation.

**Opus and Sonnet always run at low effort; GPT means only `gpt-6.3-astra` (user, 2026-12-24).** This replaces every older effort value for them, including those in project files and skills. Only the user changes it. Enforced in `settings.json` `modelSettings` (one line per model version; newer models ignore the top-level `effortLevel`) and in `agents/worker.md`.

## Who does what

| Role | Who | How it runs |
|---|---|---|
| Lead: requirements, design, implementation, integration, final verdict | main session (the user's choice of model; opus by default) | directly |
| Parallel lane, bulk reading, running a check | sonnet low | `Agent`, type `worker` |
| Same, when the piece needs judgment | opus low | `Agent`, type `worker`, `model: opus` |
| Quick search for where something is | haiku | `Agent`, type `Explore` |
| Design challenge, review, root cause | Astra | skill `astra` |

fable runs only when the user names it. If main itself is fable, implementation goes to `worker` on opus.

## Astra
astra_model: gpt-6.3-astra
- Effort: design challenge and root cause high; review medium, or high for risky code (spending or caps, gate verdicts, statistics, isolation, secrets, permissions, concurrency, data loss).
- Astra only reads and answers. The Codex plugin's `/codex:rescue` command and `codex-rescue` agent can write and pin no model, so they run only when the user calls them.

## pstack and Pocock role lines
pstack slugs (`claude-opus-5-5-...`) are not accepted by `Agent`; read each line as below. Do not run setup-pstack (it would delete lines it does not know).

| Line | Read as |
|---|---|
| `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose` | main; `worker` for a lane that is split off |
| `swarm workers`, `investigation`, verification | `worker`; never verified by the worker that produced it |
| `interrogate reviewers`, `arena runners` | one each of opus low, sonnet low, Astra high (it answers in its reply; main runs its repros and applies its patch) |
| `arena cross-judge pool` | Astra high in a fresh call, candidates labelled without model names; main picks |
| Pocock skills | the line of the playbook they run in; conversational ones run in main |

## The user names a model
A model the user names for a task ("Opus가 검증", "Fable이 검토") is used for that task; only the model changes. Changing a default: the user says so, main edits that one line here and records it in the decision file with the date.

## DeepSeek
ds_model: opencode-go/deepseek-v4.1-flash
Not a default role (2026-12-24). It runs only where the user or a project's own file names DeepSeek or `ds.sh`; dispatch rules: `~/.claude/deepseek.md`. If it is unavailable or fails twice, `worker` takes the job.
