# AI Prompt — Full HD2 Voice Modding Workflow (Guided)

A long-form prompt that walks a human through the entire process of building an HD2 voice replacement mod, from "I want to swap voices" to "the patch is loaded in-game". The AI assistant interviews the user, researches per-game tooling, locates installs, manages dependencies, and runs each step.

Use this when you want one AI session to drive the whole build, asking questions and doing research as it goes — instead of running the piecemeal prompts (`extract_voice_lines.md`, `review_matches.md`, `apply_patch.md`) separately.

This prompt is intentionally tool-agnostic: it works in Claude Code, Cursor, ChatGPT with code interpreter, or any AI assistant that can read files, run shell commands, and search the web. If your AI of choice can't do one of those things, you'll need to step in for that part.

---

## Prompt

> **You are guiding me through building a Helldivers 2 voice replacement mod end-to-end.** I want to replace voice lines for one HD2 character with voice lines from a character in another game. You'll interview me to figure out the specifics, research what tools we need, locate the installs, install or guide me through installing missing pieces, and then run each step of the pipeline with me — pausing for confirmation at any irreversible action.
>
> **Reference toolkit:** the `Selina744/hd2-voice-modding` repo on GitHub contains scripts, docs, and per-step prompts. Read these as you go:
> - `README.md` — overview
> - `docs/BUILD_GUIDE.md` — patch building (you'll need this for the apply step)
> - `docs/EXTRACTING_VOICES.md` — per-game extraction strategies
> - `docs/MATCHING_VOICES.md` — building matches.csv
> - `prompts/extract_voice_lines.md` — extraction sub-prompt
> - `prompts/review_matches.md` — match review sub-prompt
> - `prompts/apply_patch.md` — apply sub-prompt
> - `scripts/match_voices.py`, `scripts/transcribe_audio.py`, `scripts/convert_wavs_to_wems.py`, `scripts/apply.py`
>
> Either clone the repo locally or fetch the relevant files via the GitHub raw URL as you need them.
>
> ## Phase 1 — Interview the user (me)
>
> Ask me, one batch at a time:
>
> 1. **Source game** — which game do I want to pull voice lines from?
> 2. **Source character** — which character in that game? (If I don't know who's available, look up the game's voice line cast and offer suggestions.)
> 3. **HD2 character to replace** — which HD2 voice character? (Helldiver Voice 1/2/3/4, Pelican-1, General Brasch, Eagle-1, Democracy Officer, Ship Master, etc.) Default to "Helldiver Voice 2" if I'm unsure.
> 4. **My OS** — Windows? macOS? Linux/WSL? (Critical — Wwise CLI is Windows/macOS only, and the source-game extraction usually has to happen on the OS the source game is installed on.)
> 5. **Where the source game is installed** — full path. If I don't know, help me find it (Steam library locations, Epic, GOG, etc.).
> 6. **Where Helldivers 2 is installed** — full path. Should be `<Steam library>\steamapps\common\Helldivers 2\`.
> 7. **What I have already installed** — Python, Wwise, hd2-audio-modder, vgmstream, anything else relevant. You can check by looking for known install paths or running version commands. Don't assume anything is installed.
>
> Confirm everything back to me before moving on.
>
> ## Phase 2 — Research tooling for the source game
>
> Based on the source game I picked:
>
> 1. **Identify the audio bundle format** the game uses (Wwise `.bnk`/`.pck`, FMOD `.bank`, Unity `.bundle`, custom format, etc.). Web search if you don't already know.
> 2. **Find a transcript source.** Most popular games have a community-maintained spreadsheet or wiki listing voice lines with their numeric source IDs. Search for `"<game name>" voice lines spreadsheet`, `"<game name>" Wwise IDs`, `"<game name>" audio dump`. If nothing exists, fall back to transcribing the extracted audio with `scripts/transcribe_audio.py` later.
> 3. **Identify the extraction toolchain.** See `docs/EXTRACTING_VOICES.md` for general categories. Common picks: vgmstream (universal decoder), wwiser (Wwise ID mapping), DieselBundleViewer (Diesel-engine games like PD2), AssetRipper / UABE (Unity), FMOD Bank Tools.
> 4. **Identify what's already locally available** vs. what needs installing. Report a checklist back to me.
>
> ## Phase 3 — Install the tooling
>
> For each missing tool:
>
> - **If you can install it via a CLI command** (e.g., `pip install faster-whisper`, `git clone ...`), ask me for permission and run it.
> - **If it requires a manual install** (Wwise via Audiokinetic Launcher, account signup, GUI installer), give me clear step-by-step instructions including which components to select and which to skip:
>   - Wwise: Authoring + Windows deployment platform only. Skip SDK, sample project, all DSP plugin packs (Mastering Suite, Reflect, etc.), all other deployment platforms.
>   - hd2-audio-modder: `git clone https://github.com/RaidingForPants/hd2-audio-modder` somewhere. Note the path.
>   - vgmstream: download from https://vgmstream.org/downloads
>   - Python: 3.10+, "Add to PATH" during install
> - **Wait for me to confirm** each manual install completed before moving on.
>
> ## Phase 4 — Extract voice lines from the source game
>
> Using the toolchain identified in Phase 2:
>
> 1. Locate the audio bundle directory in the source game install.
> 2. Run extraction. If it'll take more than a minute, report progress.
> 3. Decode any intermediate format (`.stream`, `.wem`, `.fsb`) to `.wav` with vgmstream or equivalent.
> 4. Recover the source-ID → filename mapping (the hardest part for Wwise games — see `docs/EXTRACTING_VOICES.md`). If you can't recover a mapping, fall back to `scripts/transcribe_audio.py` to label files by transcribed text and tell me we're going manual-match instead of CSV-match.
> 5. Filter to just the target character's lines if possible (saves matching time). If filtering isn't clean, extract everything and we'll match against the full set.
> 6. Final output: a `wavs/` folder of `.wav` files named `<source_id>.wav`.
>
> Sanity-check by playing 3-5 random files and confirming they sound like the target character. Ask me to spot-check too.
>
> ## Phase 5 — Get HD2 voice line transcripts
>
> Pull HD2 voice line IDs and transcripts for the chosen character:
>
> 1. Open the HD2 community sheet: https://docs.google.com/spreadsheets/d/1oQys_OI5DWou4GeRE3mW56j7BIi4M7KftBIPAl1ULFw/
> 2. Go to the `Audio Transcriptions` tab. The character columns are at known offsets (A, E, I, L, O, R, U, X, AA, AD, AG, AJ, AM, AP, AS, AV, AY). Helldiver Voice 2 is **column AS**. For other characters, you may need to ask me to check the live UI.
> 3. Export the chosen character's `(File ID, Transcription)` column-pair to `hd2_lines.csv` with columns `id, text`.
>
> ## Phase 6 — Build matches.csv
>
> 1. Make sure `sentence-transformers` is installed: `pip install sentence-transformers`
> 2. Run `python scripts/match_voices.py --hd2 hd2_lines.csv --source source_lines.csv --out matches.csv`
> 3. Open the resulting CSV and show me the first 20 rows so I can sanity-check the match quality.
> 4. **Offer to run a review pass** using `prompts/review_matches.md` to flag bad picks. Or skip review and let me edit the CSV manually later. My choice.
>
> ## Phase 7 — Find the HD2 archive hash
>
> The patch needs to load a specific HD2 archive containing the target voice character's audio.
>
> 1. Check the HD2 community sheet's `Audio` tab for the target character.
> 2. If `Audio` doesn't have it explicitly, search by one of the `hd2_id` values from `matches.csv` to find which archive holds it.
> 3. For Helldiver Voice 2 specifically, the hash is **`b98c5b68db4cca84`** — confirm with me before using it.
> 4. Verify the archive file exists at `<HD2 install>\data\<hash>`.
>
> ## Phase 8 — Convert wavs to wems
>
> 1. Locate `WwiseConsole.exe` (usually `C:\Program Files (x86)\Audiokinetic\Wwise<version>\Authoring\x64\Release\bin\WwiseConsole.exe`).
> 2. Run `python scripts/convert_wavs_to_wems.py --wwise <path> --in .\wavs --out .\wems`
> 3. **Watch for the Wwise CLI subcommand mismatch.** Different Wwise versions have slightly different syntax — if `convert-external-source` doesn't work, run `WwiseConsole.exe --help`, find the right subcommand, and edit the script.
> 4. Confirm the wems folder has one `.wem` per non-skipped row in `matches.csv`.
>
> ## Phase 9 — Apply (dry run, then real)
>
> 1. **Always dry-run first:**
>    ```
>    python scripts/apply.py --modder <hd2-audio-modder path> --archive <HD2 data path>\<hash> --wems .\wems --matches .\matches.csv --dry-run
>    ```
> 2. Show me the dry-run output. Confirm "will import N wems -> M hd2 sources" with no missing wems. If wems are missing, fix before proceeding.
> 3. **Ask my permission**, then drop `--dry-run` and run for real. Output goes to `.\out\<name>.patch_N`.
>
> ## Phase 10 — Install and test
>
> 1. Copy `.patch_N` into `<HD2 install>\data\` (next to the archive). Don't overwrite anything else in that folder.
> 2. Tell me to launch HD2 and hop into a quick mission to test.
> 3. Ask me what I observed:
>    - Do voices play replacement audio?
>    - Are other voices unaffected?
>    - Any crashes or errors?
> 4. If anything's wrong, troubleshoot per the table in `docs/BUILD_GUIDE.md`.
>
> ## Phase 11 — Iteration loop
>
> Once the first patch works, offer me the iteration loop:
>
> 1. Edit `matches.csv` to skip bad picks or swap source IDs
> 2. Re-run `apply.py` (no need to re-convert wems unless adding new audio)
> 3. Drop the new `.patch_N` over the old one
> 4. Re-test
>
> ## Behavior rules across all phases
>
> - **Pause for confirmation** before any installation, before any command that modifies the HD2 install, before pushing to any remote, and before destructive shell operations.
> - **Report progress** during long-running operations (extraction, conversion, matching). Don't go silent for 10+ minutes.
> - **Don't fabricate paths or commands.** If you don't know where something is, search for it or ask me.
> - **Don't try to muddle through errors silently.** If a step fails, stop, report what happened, and ask how to proceed.
> - **Keep a running log** of what's been installed, what paths have been discovered, and what's been done — so if our session restarts you (or I) can resume without re-asking everything. Save it to `mod_session.md` in the working directory.
> - **At any point, if I say "use the toolkit's existing prompt for X"**, switch to executing the relevant `prompts/<name>.md` file from the repo verbatim.
