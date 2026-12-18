# Getting started

Three ways in, from least to most set-up.

## 1. Read the record

No install. The court has issued 13 binding rulings; the showcase page
[`portfolio/index.html`](../portfolio/index.html) lists each with its per-member votes and dissents, and
[`courtroom/transcripts/`](../courtroom/transcripts/) holds the transcripts they came from. To browse transcripts
in a local viewer:

```bash
./courtroom/portal/launch.sh      # chmod +x it first if you get "permission denied"
```

## 2. Run the court from the command line

Python 3.9 or newer, and one model provider: Ollama or LM Studio (local) or OpenRouter (hosted).

```bash
pip install -r litigation/requirements.txt
[ -e litigation/config.yaml ] || cp litigation/config.example.yaml litigation/config.yaml   # pick a provider
python litigation/run.py "Should we split the ingest service in two?"
./litigation/launch.sh                                                                    # interactive menu
```

The runner builds one prompt from the framework files and makes one completion call, so a single model plays the
whole court. Provider set-up, options and hearing types: [`litigation/README.md`](../litigation/README.md).

## 3. Use it as a Cursor agent

Open the repository in Cursor and type `/morningstar`. The agent definition is
[`agents/morningstar.md`](../agents/morningstar.md); the commands are in [commands](commands.md).

## Next

| To learn | Read |
|----------|------|
| Who sits on the bench and how votes work | [The court](the-court.md) |
| Every command | [Commands](commands.md) |
| What a term means | [Glossary](glossary.md) |
| What to do when something breaks | [Runbook](runbook.md) |
| The binding rules | [`courtroom/RULES.md`](../courtroom/RULES.md) |
