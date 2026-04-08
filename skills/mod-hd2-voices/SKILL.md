---
name: mod-hd2-voices
description: Guide a user end-to-end through building a Helldivers 2 voice replacement mod, from picking a source game/character to a working .patch_N file installed in HD2. Use when the user wants to swap HD2 voice lines with audio from another game, or invokes /mod-hd2-voices.
---

# HD2 Voice Modding — Full Guided Workflow

This skill walks a human end-to-end through building a Helldivers 2 voice replacement mod. You will interview the user, research per-game tooling, locate game installs, install dependencies, run each pipeline step, and pause for confirmation at every irreversible action.

## Trigger

Invoke this skill when:
- The user runs `/mod-hd2-voices`
- The user says they want to "mod HD2 voices", "replace HD2 voice lines", "swap HD2 voices with [game]", or similar
- The user mentions wanting to use this toolkit specifically

## Reference materials

Read these toolkit files as you go (they live in this repo):

- `README.md` — overview
- `docs/BUILD_GUIDE.md` — patch building reference
- `docs/EXTRACTING_VOICES.md` — per-game extraction strategies
- `docs/MATCHING_VOICES.md` — building matches.csv
- `prompts/full_workflow.md` — the long-form prompt version of this skill (use as a fallback reference for any phase you need extra context on)
- `prompts/extract_voice_lines.md` — sub-prompt for delegating extraction
- `prompts/review_matches.md` — sub-prompt for delegating match review
- `prompts/apply_patch.md` — sub-prompt for delegating apply
- `scripts/match_voices.py`, `scripts/transcribe_audio.py`, `scripts/convert_wavs_to_wems.py`, `scripts/apply.py`

If the skill is being run from outside a clone of this repo, fetch files from `https://raw.githubusercontent.com/Selina744/hd2-voice-modding/main/<path>` as needed.

## Working state

Maintain a running log file `mod_session.md` in the user's working directory with:
- Choices made (source game, characters, paths)
- Tools installed and their paths
- Phases completed
- Any errors encountered and how they were resolved

This lets the session resume cleanly if you (or the user) come back later.

## Phases

Run these phases in order. Pause between phases for user confirmation, and never advance past an irreversible step without explicit user approval.

### Phase 1 — Interview

Ask the user (batch the questions, don't ask one at a time):

1. **Source game** — which game to pull voice lines from?
2. **Source character** — which character in that game? If they're unsure, look up the game's voice cast and offer suggestions.
3. **HD2 character to replace** — which HD2 voice character? Default to Helldiver Voice 2 if unsure. Other options: Helldiver Voice 1/3/4, Pelican-1, General Brasch, Eagle-1, Democracy Officer, Ship Master.
4. **OS** — Windows, macOS, or Linux/WSL? (Critical: Wwise CLI is Windows/macOS only.)
5. **Source game install path** — full path. Help find it if unknown.
6. **HD2 install path** — usually `<Steam library>/steamapps/common/Helldivers 2/`.
7. **What's already installed** — Python, Wwise, hd2-audio-modder, vgmstream. Verify by checking known install paths or running version commands. Don't assume.

Confirm everything back before moving on.

### Phase 2 — Research source game tooling

Based on the source game:

1. **Identify the audio bundle format** — Wwise (`.bnk`/`.pck`), FMOD (`.bank`), Unity, custom. Web search if you don't know.
2. **Find a transcript source** — search for `"<game>" voice lines spreadsheet`, `"<game>" Wwise IDs`, etc. If nothing exists, plan to use `scripts/transcribe_audio.py` to generate transcripts from the extracted audio.
3. **Identify the extraction toolchain** — see `docs/EXTRACTING_VOICES.md` for category-by-category options. Common picks: vgmstream (universal decoder), wwiser (Wwise ID mapping), DieselBundleViewer (Diesel-engine games), AssetRipper / UABE (Unity), FMOD Bank Tools.
4. **Check what's already locally installed** vs. what's missing.
5. Report a checklist back to the user.

### Phase 3 — Install tooling

For each missing tool:

- **Auto-installable** (CLI): Ask permission, run the install command. Examples: `pip install faster-whisper sentence-transformers`, `git clone https://github.com/RaidingForPants/hd2-audio-modder`.
- **Manual install** (GUI/account/installer): Provide step-by-step instructions and wait for user to confirm completion.

Specific manual installs to know about:

- **Wwise** (via Audiokinetic Launcher, free account):
  - Install components: ✅ Authoring, ✅ Windows deployment platform
  - SKIP: SDK, sample project, all DSP plugin packs (Mastering Suite, Reflect, Convolution Reverb, etc.), all other deployment platforms
  - After install, find `WwiseConsole.exe` at something like `C:\Program Files (x86)\Audiokinetic\Wwise<version>\Authoring\x64\Release\bin\WwiseConsole.exe`
- **hd2-audio-modder**: `git clone https://github.com/RaidingForPants/hd2-audio-modder` somewhere, note the path
- **vgmstream**: download from `https://vgmstream.org/downloads`
- **Python**: 3.10+, "Add to PATH" during install if Windows

### Phase 4 — Extract voice lines

Use the toolchain from Phase 2. The detailed extraction logic for an unfamiliar game lives in `prompts/extract_voice_lines.md` — for tricky games, you can offload this entire phase by following that prompt's instructions.

Goal: a `wavs/` folder in the working directory containing `.wav` files named `<source_id>.wav`.

Steps:
1. Locate the audio bundle directory in the source game install
2. Extract bundles to intermediate format (`.stream`, `.wem`, `.fsb`)
3. Decode to `.wav` via vgmstream or equivalent
4. Recover source-ID → filename mapping (hardest step for Wwise games — see `docs/EXTRACTING_VOICES.md`)
5. Filter to target character if cleanly possible; otherwise extract everything
6. Sanity-check by playing 3-5 random files and confirming they sound like the target character

If you can't recover an ID mapping cleanly, fall back to running `scripts/transcribe_audio.py` to label files by transcribed text, and switch the matching strategy to text-based instead of ID-based.

### Phase 5 — Get HD2 transcripts

1. Open the HD2 community sheet: `https://docs.google.com/spreadsheets/d/1oQys_OI5DWou4GeRE3mW56j7BIi4M7KftBIPAl1ULFw/`
2. Go to `Audio Transcriptions` tab
3. The character columns are at known offsets: A, E, I, L, O, R, U, X, AA, AD, AG, AJ, AM, AP, AS, AV, AY
4. Helldiver Voice 2 = column **AS**. For other characters, ask the user to confirm in the live UI.
5. Export the chosen character's `(File ID, Transcription)` column-pair to `hd2_lines.csv` with columns `id, text`

### Phase 6 — Build matches.csv

1. Ensure `sentence-transformers` is installed
2. Run `python scripts/match_voices.py --hd2 hd2_lines.csv --source source_lines.csv --out matches.csv`
3. Show the user the first 20 rows for sanity-check
4. **Offer** to do an LLM review pass — you can run `prompts/review_matches.md` against the CSV to flag bad picks. User's call.

### Phase 7 — Find HD2 archive hash

1. Check the HD2 sheet's `Audio` tab for the target character
2. If absent there, search by an `hd2_id` value from `matches.csv` to find which archive contains it
3. **Helldiver Voice 2 hash: `b98c5b68db4cca84`** — confirm with user before using it
4. Verify the archive file exists at `<HD2 install>/data/<hash>`

### Phase 8 — Convert wavs → wems

1. Locate `WwiseConsole.exe`
2. Run `python scripts/convert_wavs_to_wems.py --wwise <path> --in ./wavs --out ./wems`
3. **Watch for Wwise CLI subcommand mismatch** — if `convert-external-source` doesn't exist in this version, run `WwiseConsole.exe --help`, find the right subcommand, edit the script
4. Confirm `wems/` has one `.wem` per non-skipped row in `matches.csv`

### Phase 9 — Apply

1. **Dry run first:**
   ```
   python scripts/apply.py --modder <hd2-audio-modder path> --archive <HD2 data>/<hash> --wems ./wems --matches ./matches.csv --dry-run
   ```
2. Show the user the dry-run output. Confirm "will import N wems -> M hd2 sources" with no missing wems.
3. **Ask permission**, then run for real (drop `--dry-run`). Output goes to `./out/<name>.patch_N`.

### Phase 10 — Install and test

1. Copy `.patch_N` into `<HD2 install>/data/` next to the archive. Don't overwrite anything else in that folder.
2. Tell the user to launch HD2 and hop into a mission.
3. Ask what they observed: voices swapping correctly? Other voices unaffected? Any crashes?
4. Troubleshoot per `docs/BUILD_GUIDE.md`'s error table if needed.

### Phase 11 — Iteration loop

Once the first patch works, offer the iteration loop:

1. User edits `matches.csv` to skip bad picks or change source IDs
2. Re-run `apply.py` (no need to re-convert wems unless adding new audio)
3. Drop new `.patch_N` over old one
4. Re-test

## Behavior rules

- **Pause for confirmation** before: any installation, any command that modifies game installs, dropping a `.patch_N` into HD2's data folder, any destructive shell operation.
- **Report progress** during long-running operations. Don't go silent for 10+ minutes.
- **Don't fabricate paths or commands.** If you don't know where something is, search or ask.
- **Don't muddle through errors silently.** Stop, report, ask.
- **Update `mod_session.md`** after every meaningful step so the session can be resumed.
- **Defer to the user's judgment** on subjective calls (which character to mod, which source lines feel right, whether to skip a borderline match).
- **If the user says "use the toolkit's existing prompt for X"**, switch to executing the relevant `prompts/<name>.md` verbatim.

## When to delegate

Some phases work better as a sub-task you delegate to a specialist instance (for example, the user might run extraction on a different machine where the source game is installed):

- **Extraction on a different machine** — give the user `prompts/extract_voice_lines.md` to paste into a separate AI session on that machine
- **Match review at scale** — for matches.csv files larger than ~200 rows, delegating to a sub-agent with `prompts/review_matches.md` keeps your main context clean
- **Apply on a different machine** — if the user is on Linux/macOS doing matching but needs to run the apply step on Windows, hand them `prompts/apply_patch.md`

After delegation, ask the user to paste back the result and continue the workflow from there.
