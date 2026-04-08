# Build Guide — Generating an HD2 Voice Patch

How to take a `matches.csv` + a folder of replacement `.wav` files and produce a `.patch_N` file you can drop into Helldivers 2.

## Pre-requisites (one-time setup, Windows)

1. **Python 3.10+** — https://www.python.org/downloads/ (check "Add Python to PATH" during install)
2. **hd2-audio-modder** — `git clone https://github.com/RaidingForPants/hd2-audio-modder` somewhere local. Note the folder path.
3. **Wwise Authoring Tool with CLI** — sign up free at https://www.audiokinetic.com, install the Audiokinetic Launcher, install latest Wwise:
   - ✅ **Authoring** (provides `WwiseConsole.exe`)
   - ✅ **Windows** deployment platform
   - ❌ Skip SDK, sample project, all DSP plugin packs, all other deployment platforms
4. **Helldivers 2** installed via Steam.

`WwiseConsole.exe` lives at something like `C:\Program Files (x86)\Audiokinetic\Wwise<version>\Authoring\x64\Release\bin\WwiseConsole.exe`.

## Inputs you need

Lay out a working folder like this:

```
my_mod/
├── matches.csv          # the mapping (see below)
├── wavs/                # one .wav per source_id, named <source_id>.wav
│   ├── 89102658.wav
│   ├── 146504901.wav
│   └── ...
└── (wems/ will appear here after step 1)
```

### `matches.csv` format

| Column | Meaning |
|---|---|
| `hd2_id` | HD2 source ID of the voice line to **replace** (64-bit number) |
| `hd2_text` | HD2 line transcript (for reference only) |
| `source_id` | Replacement audio ID — must match a `<source_id>.wav` in `wavs/` |
| `source_text` | Replacement audio transcript (for reference only) |
| `score` | (optional) Match similarity score |
| `status` | `reviewed` to apply, `skip` / `no_match` / empty to skip |

> **Backwards compatibility:** `apply.py` also accepts CSVs with column `pd_id` instead of `source_id` (used by older Chains-only CSVs).

You can have multiple `hd2_id` rows pointing at the same `source_id` (one source line replaces multiple HD2 lines). The script handles this.

## Steps

### 1. Convert wavs to wems

From your working folder:

```powershell
python <repo>\scripts\convert_wavs_to_wems.py `
  --wwise "C:\Program Files (x86)\Audiokinetic\Wwise<version>\Authoring\x64\Release\bin\WwiseConsole.exe" `
  --in .\wavs `
  --out .\wems
```

Re-running skips files already converted. The exact `WwiseConsole.exe` subcommand name varies between Wwise versions — if `convert-external-source` doesn't exist in yours, run `WwiseConsole.exe --help` and edit the script.

### 2. Find the HD2 archive hash

The HD2 game stores audio in archives named by 16-character hex hashes (e.g. `b98c5b68db4cca84`). You need the specific archive containing the voice character you're modding.

1. Open the HD2 community sheet: https://docs.google.com/spreadsheets/d/1oQys_OI5DWou4GeRE3mW56j7BIi4M7KftBIPAl1ULFw/
2. Go to the `Audio` tab
3. Search for your target voice character (e.g. "Helldiver Voice 2")
4. Grab the archive hash from that row

For Helldiver Voice 2 specifically, the hash is **`b98c5b68db4cca84`**.

### 3. Dry-run apply

```powershell
python <repo>\scripts\apply.py `
  --modder C:\path\to\hd2-audio-modder `
  --archive "C:\Program Files (x86)\Steam\steamapps\common\Helldivers 2\data\<archive_hash>" `
  --wems .\wems `
  --matches .\matches.csv `
  --dry-run
```

Look for:
- `loaded N unique source_ids covering M hd2 source ids` — confirms CSV parsed
- `will import N wems -> M hd2 sources` — confirms all needed wems are present
- A `WARNING` listing any missing wems — fix before the real run

### 4. Real apply

Drop `--dry-run`. The patch lands in `.\out\<name>.patch_N`.

### 5. Install

Copy the `.patch_N` file into HD2's data folder, next to the archive you patched:

```
<Steam>\steamapps\common\Helldivers 2\data\<archive_hash>.patch_N
```

Launch HD2 and test in-game.

## Iteration loop

Quick refinement after a successful first build:

1. Open `matches.csv` in a spreadsheet
2. Set `status = skip` on any bad picks (or change `source_id` to a different replacement)
3. Re-run `apply.py` (no need to re-convert wems if you didn't add new wavs)
4. Drop the new `.patch_N` over the old one
5. Re-launch HD2

The convert step is the slow one. Apply is seconds.

## Common errors

| Error | Cause | Fix |
|---|---|---|
| `Could not import core.py from <path>` | Wrong `--modder` path | Point at the hd2-audio-modder repo root |
| `WARNING: N source_ids have no .wem` | Missing wems | Add wavs and re-convert, or set rows to `skip` |
| `NotImplementedError` from `import_files` | `--wems` pointed at `.wav` files | Run convert step first, point at `wems/` |
| Patch loads but voices unchanged | Wrong archive hash | The `hd2_id` values in your CSV must live in the archive you loaded |
| HD2 crashes on load | Wem encoding mismatch | Re-convert with `--platform Windows`, default Vorbis quality |
