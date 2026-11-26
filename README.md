# lorestrom-plugins

A plugin marketplace for Claude Code and Codex holding **lorestrom**: minerva's lifecycle
(propose, work, review, promote, ship, cleanup) with every durable record kept in
[Lorestrom](https://www.lorestrom.com), a shared workspace that several repositories, people
and agents read through its MCP server.

| Plugin | Version | What it does |
|--------|---------|--------------|
| [lorestrom](plugins/lorestrom/README.md) | 0.6.0 | Links a repository to a Lorestrom project, migrates its `.minerva/` records there, and runs the lifecycle and its orchestrators on Lorestrom |

## Install

You need a Lorestrom account and organization, with the organization's MCP server connected in
your host: see the plugin's [Setup](plugins/lorestrom/README.md#setup).

- **Claude Code:** `/plugin marketplace add onerlaw/lorestrom-plugins`, then
  `/plugin install lorestrom@lorestrom-plugins`.
- **Codex:** `codex plugin marketplace add onerlaw/lorestrom-plugins`, then
  `codex plugin add lorestrom@lorestrom-plugins`.
- **From a clone:** `./install.sh lorestrom --host both` (`--host claude` or `--host codex` for
  one host). It needs Python 3.11+ and, for Codex, the `codex` CLI.

Installed lorestrom from honerlaw/agent-marketplace (`lorestrom@agent-marketplace`, up to
0.5.1)? That copy no longer updates: see
[Moving from agent-marketplace](plugins/lorestrom/README.md#moving-from-agent-marketplace).

## History

lorestrom was developed in
[honerlaw/agent-marketplace](https://github.com/honerlaw/agent-marketplace), beside minerva,
until 0.5.1. Its commits came here with it, so `git log -- plugins/lorestrom` covers 0.1.0
onward; the `(#NNN)` in those commit subjects are agent-marketplace pull requests.

## Tests

```sh
pip install pytest
git clone https://github.com/honerlaw/agent-marketplace ../agent-marketplace   # or set MINERVA_ROOT
python -m pytest tests/
```

lorestrom ports minerva, so the tests read a minerva checkout: the copies of minerva's scripts
must stay byte-identical, and the ported skills keep minerva's contracts. The run stops,
rather than skipping those tests, when no checkout is found. CI uses the commit in
`tests/minerva.ref` on every change and agent-marketplace's `main` daily; see
`.github/workflows/tests.yml` and the plugin README's Maintainer notes for what to do when the
daily run fails.

## License

MIT
