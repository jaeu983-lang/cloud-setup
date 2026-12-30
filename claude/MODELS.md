Level: L2  Parent: CLAUDE.md#우선순위

# Model assignment

This file maps roles to models and effort levels. The build fills in model IDs and default effort from `common/models.json`. See CLAUDE.md for dispatch and the `astra` skill for invocation.

**Opus always runs at low effort; GPT means only `{{astra}}`, at low or medium, never higher.** This beats every other effort value for them, including those in project files and skills. Only the user changes it. Model IDs come from common/models.json. Enforced in `settings.json` `modelSettings` (one line per model version; newer models ignore the top-level `effortLevel`) and in `agents/worker.md`.

## Who does what

| Role | Who | How it runs |
|---|---|---|
| Lead: requirements, design, implementation, integration, final verdict | Claude Opus 5.6 (`{{opus}}`, {{opus_effort}}) | directly |
| Design challenge, root cause, review (rule documents included) | Astra medium | skill `astra`: `design`, `diagnose`, `review` |
| Independent check when Astra fails | Opus 5.6 Low | fresh read-only `opus-reviewer` |
| Test writing | Astra low; `worker` only when Astra cannot run | skill `astra`: `test` |
| Bulk reading, running a check, parallel lane | Astra low | skill `astra`: `read`, `verify`, `build` |
| The row above, when the piece needs judgment, the network or Claude's tools, or Astra cannot run | opus low | `Agent`, type `worker` |
| Quick search for where something is | lead | directly |

fable and sonnet run only when the user names them. If main itself is fable, implementation goes to `worker` on opus.

## Astra
astra_model: {{astra}}
astra_medium: design diagnose review
astra_low: test read verify build
- `astra.sh` reads these three lines and refuses an effort above medium. A `review` of what Astra built or wrote is a fresh call. The Codex plugin's `/codex:rescue` command and `codex-rescue` agent can write and pin no model, so they run only when the user calls them.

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
A model the user names for a task ("Opus가 검증", "Fable이 검토") is used for that task; only the model changes. Changing a default: the user says so, main edits the corresponding source in cloud-setup and records it with the date in DECISIONS.md of the `cloud-setup` repository.

## DeepSeek
ds_model: opencode-go/deepseek-v4.1-flash
Not a default role. It runs only where the user or a project's own file explicitly names DeepSeek or `ds.sh`; dispatch rules: `~/.claude/deepseek.md`. If it is unavailable or fails twice, `worker` takes the job.
