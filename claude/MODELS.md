Level: L2  Parent: CLAUDE.md#astra-dispatch

# Model assignment

Owner of every model name and effort level. Other files cite roles, not models. When each role is called: CLAUDE.md Astra dispatch. How Astra is called: skill `astra`.

**Opus always runs at low effort; GPT means `{{astra}}`, at low or high, nothing between or above; `{{luna}}` only where When Claude usage runs short names it.** This beats every other effort value for them, including those in project files and skills. Only the user changes it. Model IDs come from common/models.json. Enforced in `settings.json` `modelSettings` (one line per model version; newer models ignore the top-level `effortLevel`) and in `agents/worker.md`.

## Who does what

| Role | Who | How it runs |
|---|---|---|
| Lead: requirements, design, implementation, integration, final verdict | Claude Opus 5.6 (`{{opus}}`, {{opus_effort}}) | directly |
| Design challenge, root cause, review (rule documents included) | Astra high | skill `astra`: `design`, `diagnose`, `review` |
| Independent check when Astra fails | Opus 5.6 Low | fresh read-only `opus-reviewer` |
| Test writing | Astra low; `worker` only when Astra cannot run | skill `astra`: `test` |
| Bulk reading, running a check | Astra low; high when a `read` must connect causes across files | skill `astra`: `read`, `verify` |
| Parallel lane, migration, mechanical change across files | Astra high | skill `astra`: `build` |
| The two rows above, when the piece needs judgment, the network or Claude's tools, or Astra cannot run | opus low | `Agent`, type `worker` |
| Quick search for where something is | lead | directly |

fable and sonnet run only when the user names them. If main itself is fable, implementation goes to `worker` on opus.

## Astra
astra_model: {{astra}}
luna_model: {{luna}}
astra_high: design diagnose review build
astra_low: test read verify
- `astra.sh` reads these four lines and refuses any effort but low and high. A `review` of what Astra built or wrote is a fresh call. The Codex plugin's `/codex:rescue` command and `codex-rescue` agent can write and pin no model, so they run only when the user calls them.

## When Claude usage runs short
Applies when a Claude call is refused for a usage limit, the user says usage is short, or main runs on another model because of the limit. It ends when the limit resets. Say once which model stands in. It also covers a Claude model the user named for the task, unless the user said to wait for it.

| Short | Stand-in | How |
|---|---|---|
| Opus | Astra high, the closest to Opus low | skill `astra` in the mode that fits; `--effort high` for `read`, `verify` and `test`. The remaining main session still integrates and decides |
| Sonnet | Astra low | skill `astra` in the mode that fits, always with `--effort low` |
| Haiku | Luna low | skill `astra`: `read --model luna`, for simple lookup and extraction only |

- These rows replace the `worker` and `opus-reviewer` fallbacks while Opus is short. If the stand-in fails too, or the piece needs the network or Claude's tools, main does it directly; an independent review that nobody could give is reported as missing.
- What Astra built is reviewed by a fresh Astra call when Opus cannot review; say that the same model reviewed it.
- A limit shared by every Claude model stops the main session itself, so nothing here can run. The user continues in Codex, where Astra is the main model.

## pstack and Pocock role lines
pstack slugs (`claude-opus-5-5-...`) are not accepted by `Agent`; read each line as below. Do not run setup-pstack (it would delete lines it does not know).

| Line | Read as |
|---|---|
| `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose` | main; a split-off lane as in the table above |
| `swarm workers`, `investigation`, verification | Astra at the effort Who does what gives for that work; never verified by the call or worker that produced it |
| `interrogate reviewers`, `arena runners` | opus low and Astra high (it answers in its reply; main runs its repros and applies its patch) |
| `arena cross-judge pool` | Astra high in a fresh call, candidates labelled without model names; main picks |
| Pocock skills | the line of the playbook they run in; conversational ones run in main |

## The user names a model
A model the user names for a task ("Opus가 검증", "Fable이 검토") is used for that task; only the model changes. Changing a default: the user says so, main edits the corresponding source in cloud-setup and records it with the date in DECISIONS.md of the `cloud-setup` repository.
