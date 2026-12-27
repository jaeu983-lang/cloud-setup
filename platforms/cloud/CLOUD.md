## In the cloud
Only the cloud copy of this file has this section; where it differs from the text above, it wins.

- In a disposable workspace with an approved session branch, save work there by committing and pushing before stopping. The shared Stops rules apply to other branches, merges and pull requests.
- Other projects are there only if the user attached their repositories, as folders beside this one, under their GitHub names. In a session with several repositories their AGENTS.md files do not load by themselves: read the one of the project you work in before you change it.
- Only on the PC: Outlook, Bloomberg, LSEG, the `Y:` drive, the D drive, the Atlas plugin, agentmemory, TokenEconomizer. When a task needs one, do the rest and say what is left for the PC.
- ponytail comes with the setup script. When a session starts without its "PONYTAIL MODE ACTIVE" text, its place in Code writing is taken by the two pstack principles that ponytail otherwise replaces: read `~/.claude/skills/principle-laziness-protocol/SKILL.md` and `~/.claude/skills/principle-subtract-before-you-add/SKILL.md` before writing code.
- The installer applies skills-policy.tsv to its pstack files.
- karpathy-guidelines and the Pocock skills are here only if the user added those plugins on claude.ai. If a rule names one that is missing, follow the rule's own words and go on.
- Astra: when Codex is not signed in, the start hook prints an address and a code: keep authentication codes in the private terminal and tell the user how to open it. The code lasts 15 minutes; `bash ~/.claude/bin/codex_login.sh` gives a new one. A missing login or a 401 triggers the independent Opus fallback. A saved login status alone does not prove model access. Never ask for a token or a key, and never write or print one; only the user sets `CODEX_AUTH_1`..`3`.
- DeepSeek: when it may run is still MODELS.md DeepSeek. `ds.sh` works here if the environment has the OpenCode key as a network secret. On `REFUSED` or `UNREACHABLE` say once what the user has to set (the line names it) and use the fallback.
