Level: L2  Parent: CLAUDE.md#precedence

# Model assignment

Owner of every model name and effort level. Other files cite roles, not models. When each role is called: CLAUDE.md Delegation.

**Opus always runs at low effort; GPT means only `gpt-6.3-astra` (user, 2026-12-24), at low or medium, never higher; Astra low takes every former Sonnet role (user, 2026-12-26).** This replaces every older effort value for them, including those in project files and skills. Only the user changes it. Enforced in `settings.json` `modelSettings` (one line per model version; newer models ignore the top-level `effortLevel`) and in `agents/worker.md`.

## Who does what

| Role | Who | How it runs |
|---|---|---|
| Lead: requirements, design, implementation, integration, final verdict | main session (the user's choice of model; opus by default) | directly |
| Bulk reading, running a check, parallel lane | Astra low | skill `astra`: `read`, `verify`, `build` |
| Same, when the piece needs judgment, the network or Claude's tools, or Astra cannot run | opus low | `Agent`, type `worker` |
| Quick search for where something is | haiku | `Agent`, type `Explore` |
| Design challenge, review, root cause | Astra medium | skill `astra`: `design`, `review`, `diagnose` |

fable and sonnet run only when the user names them. If main itself is fable, implementation goes to `worker` on opus.

## Astra
astra_model: gpt-6.3-astra
- `astra.sh` sets the effort by mode and refuses anything above medium. Only `build` may edit, in its own worktree; main reviews that diff, and a `review` of it is a fresh call. The Codex plugin's `/codex:rescue` command and `codex-rescue` agent can write and pin no model, so they run only when the user calls them.

## pstack and Pocock role lines
pstack slugs (`claude-opus-5-5-...`) are not accepted by `Agent`; read each line as below. Do not run setup-pstack (it would delete lines it does not know).

| Line | Read as |
|---|---|
| `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose` | main; a split-off lane as in the table above |
| `swarm workers`, `investigation`, verification | Astra low; never verified by the call or worker that produced it |
| `interrogate reviewers`, `arena runners` | opus low and Astra medium (it answers in its reply; main runs its repros and applies its patch) |
| `arena cross-judge pool` | Astra medium in a fresh call, candidates labelled without model names; main picks |
| Pocock skills | the line of the playbook they run in; conversational ones run in main |

## The user names a model
A model the user names for a task ("Opus가 검증", "Fable이 검토") is used for that task; only the model changes. Changing a default: the user says so, main edits that one line here and records it in the decision file with the date.

## DeepSeek
ds_model: opencode-go/deepseek-v4.1-flash
Not a default role (2026-12-24). It runs only where the user or a project's own file names DeepSeek or `ds.sh`; dispatch rules: `~/.claude/deepseek.md`. If it is unavailable or fails twice, `worker` takes the job.
