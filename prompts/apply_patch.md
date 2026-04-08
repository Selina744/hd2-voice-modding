# AI Prompt — Apply a voice patch on Windows

Use this prompt with an AI agent on the **Windows machine that has Helldivers 2 installed**, after you've prepared a working folder with `matches.csv` and `wavs/`. The agent installs the toolchain, runs the conversion, applies the patch, and walks through troubleshooting.

---

## Prompt

> **Task: Build and install an HD2 voice replacement patch**
>
> I have a working folder at `<path>` containing:
> - `matches.csv` — mapping of HD2 voice IDs to replacement source IDs
> - `wavs/` — replacement `.wav` files named `<source_id>.wav`
>
> I also have the `hd2-voice-modding` repo at `<repo path>` containing the `apply.py` and `convert_wavs_to_wems.py` scripts I need.
>
> **Goal:** produce a `.patch_N` file, drop it into HD2's data folder, and confirm it loads in-game.
>
> **HD2 archive hash to use:** `<archive hash>`
>
> *(For Helldiver Voice 2 the hash is `b98c5b68db4cca84`. For other voices, look it up in the `Audio` tab of the HD2 community sheet at https://docs.google.com/spreadsheets/d/1oQys_OI5DWou4GeRE3mW56j7BIi4M7KftBIPAl1ULFw/)*
>
> **Steps:**
>
> 1. **Verify pre-requisites are installed:**
>    - Python 3.10+
>    - `git clone https://github.com/RaidingForPants/hd2-audio-modder` somewhere local
>    - Wwise Authoring Tool with CLI — installed via Audiokinetic Launcher (free account). Need only the **Authoring** component and **Windows** deployment platform; skip SDK, sample project, and all DSP plugin packs.
>    - Find `WwiseConsole.exe` — usually at `C:\Program Files (x86)\Audiokinetic\Wwise<version>\Authoring\x64\Release\bin\WwiseConsole.exe`
>    - Find HD2's data folder — usually `C:\Program Files (x86)\Steam\steamapps\common\Helldivers 2\data\`
>    - Report the actual paths you found.
>
> 2. **Convert wavs → wems** by running `convert_wavs_to_wems.py`:
>    ```powershell
>    python <repo path>\scripts\convert_wavs_to_wems.py `
>      --wwise "<full path to WwiseConsole.exe>" `
>      --in .\wavs `
>      --out .\wems
>    ```
>    The exact `WwiseConsole.exe` subcommand syntax differs between Wwise versions. If `convert-external-source` doesn't exist in your version, run `WwiseConsole.exe --help` and edit the script to use the right subcommand. Report which subcommand worked.
>
> 3. **Dry-run apply** to verify everything is in place:
>    ```powershell
>    python <repo path>\scripts\apply.py `
>      --modder C:\path\to\hd2-audio-modder `
>      --archive "C:\Program Files (x86)\Steam\steamapps\common\Helldivers 2\data\<archive hash>" `
>      --wems .\wems `
>      --matches .\matches.csv `
>      --dry-run
>    ```
>    Report the dry-run output verbatim — especially the "loaded N source_ids covering M hd2 source ids" line and any warnings about missing wems.
>
> 4. **Real apply** (drop `--dry-run`). The patch lands in `.\out\<name>.patch_N`.
>
> 5. **Install the patch:**
>    - Copy `.\out\<name>.patch_N` into HD2's data folder, next to the archive (`<archive hash>.patch_N` style filename)
>    - Don't overwrite anything else in the data folder
>
> 6. **Smoke test:**
>    - Launch HD2
>    - Hop into a quick mission
>    - Confirm the modded voice character now plays the replacement audio
>    - Confirm other voices are unaffected
>    - Report what you observed
>
> **Things to report back:**
> - All paths discovered (Wwise, hd2-audio-modder, HD2 data folder)
> - Which `WwiseConsole.exe` subcommand worked for conversion
> - Number of wems produced vs expected (count of unique source_ids in matches.csv)
> - Dry-run output
> - Real-apply output and the path to the produced `.patch_N`
> - In-game observations
> - Any errors at any step — don't try to muddle through silently
>
> **Constraints:**
> - Don't push, force, or modify anything in the HD2 install except dropping the `.patch_N` into `data/`
> - If the game crashes on launch after installing the patch, **immediately remove the `.patch_N`** and report the crash before trying anything else
> - If a tool requires a paid license or unexpected account signup, stop and ask
