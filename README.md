# HD2 Voice Modding Toolkit

Tools, scripts, and AI prompts for replacing Helldivers 2 voice lines with voice lines from other games.

## What this is

A pipeline for building HD2 voice replacement mods:

1. **Extract** voice lines from a source game (Payday 2, etc.) — usually requires per-game tools
2. **Match** source-game lines to HD2 lines semantically (Python + sentence embeddings)
3. **Convert** the chosen audio to Wwise `.wem` format (Wwise CLI on Windows)
4. **Apply** the mapping with `apply.py` to produce a `.patch_N` file
5. **Drop** the patch into HD2's data folder, launch, enjoy

The toolkit is game-agnostic on the source side — you just need a folder of `.wav` files named after their source IDs, plus a CSV that maps HD2 source IDs → those replacement IDs.

## Repo layout

```
scripts/   Python tools for matching, transcribing, converting, and applying
docs/      Step-by-step guides
prompts/   AI prompts for the parts that need an LLM (extraction, matching review, full workflow)
skills/    Claude Code skills (installable as slash commands)
examples/  Example matches.csv files from real mods
```

## Easiest path: let an AI walk you through it

If you'd rather not run each step by hand, there's a guided AI workflow that interviews you, researches the right tools for your source game, installs dependencies, and runs each phase with confirmation prompts:

- **Using Claude Code:** install the skill from `skills/mod-hd2-voices/` and run `/mod-hd2-voices`. See [`skills/README.md`](skills/README.md).
- **Using any other AI assistant:** paste [`prompts/full_workflow.md`](prompts/full_workflow.md) into a Claude/ChatGPT/Cursor session and follow along.

## Quick start

If you just want to **build a patch from an existing matches CSV**:

1. Read [`docs/BUILD_GUIDE.md`](docs/BUILD_GUIDE.md)
2. Install pre-reqs (Python, hd2-audio-modder, Wwise CLI)
3. Put your `.wav` files into `wavs/` named `<id>.wav`
4. Run `scripts/convert_wavs_to_wems.py` then `scripts/apply.py`

If you want to **build a new mod from scratch** for a different source game or HD2 character:

1. Read [`docs/EXTRACTING_VOICES.md`](docs/EXTRACTING_VOICES.md) for how to pull audio from your source game
2. Read [`docs/MATCHING_VOICES.md`](docs/MATCHING_VOICES.md) for how to generate a `matches.csv`
3. Then follow the build guide above

## Credits & resources

- **hd2-audio-modder** by RaidingForPants — https://github.com/RaidingForPants/hd2-audio-modder — the underlying patcher we drive via `core.py`
- **HD2 community sheet** — https://docs.google.com/spreadsheets/d/1oQys_OI5DWou4GeRE3mW56j7BIi4M7KftBIPAl1ULFw/ — source for HD2 voice line transcripts and archive hashes
- **Wwise** by Audiokinetic — https://www.audiokinetic.com — required for `.wav` → `.wem` conversion
- **vgmstream** — https://vgmstream.org — decodes `.stream`/`.wem` audio from many games
- **wwiser** by bnnm — https://github.com/bnnm/wwiser — Wwise `.bnk` parser, useful for some games
- **faster-whisper** — https://github.com/SYSTRAN/faster-whisper — used for batch transcription
- **sentence-transformers** — https://www.sbert.net — semantic similarity matching

## License

MIT — see [`LICENSE`](LICENSE).
