
## In the cloud
Only the cloud copy of this file has this section; where it differs from the text above, it wins.

- The workspace is a fresh Linux clone that is thrown away later. Commit and push to the session's own branch before you stop: here that is saving, not publishing. Merging, pushing to another branch and opening a PR keep the stops above.
- Other projects are there only if the user attached their repositories, as folders beside this one, under their GitHub names. In a session with several repositories their AGENTS.md files do not load by themselves: read the one of the project you work in before you change it.
- Only on the PC: Outlook, Bloomberg, LSEG, the `Y:` drive, the D drive, the Atlas plugin, agentmemory, TokenEconomizer. When a task needs one, do the rest and say what is left for the PC.
- ponytail comes with the setup script. When a session starts without its "PONYTAIL MODE ACTIVE" text, its place in Code writing is taken by the two pstack principles that ponytail otherwise replaces: read `~/.agents/skills/principle-laziness-protocol/SKILL.md` and `~/.agents/skills/principle-subtract-before-you-add/SKILL.md` before writing code.
- `skills-policy.tsv` is not here. The setup script has applied its states to the pstack skills; nothing re-applies them.
- karpathy-guidelines and the Pocock skills are here only if the user added those plugins on claude.ai. If a rule names one that is missing, follow the rule's own words and go on.
- Astra: when Codex is not signed in, the start hook prints an address and a code: put both at the top of your first reply, then go on. The code lasts 15 minutes; `bash ~/.claude/bin/codex_login.sh` gives a new one. Until then `astra.sh` exits 6 (skill `astra` says what follows). Never ask for a token or a key, and never write or print one; only the user sets `CODEX_AUTH_1`..`3`.
- DeepSeek: when it may run is still MODELS.md DeepSeek. `ds.sh` works here if the environment has the OpenCode key as a network secret. On `REFUSED` or `UNREACHABLE` say once what the user has to set (the line names it) and use the fallback.
