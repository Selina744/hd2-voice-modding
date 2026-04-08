# AI Prompt — Extract Voice Lines from a Source Game

Use this prompt with an AI coding agent (Claude Code, Cursor, etc.) running on the **Windows machine that has the source game installed**. The agent will identify the audio bundle format, install the right tools, extract all voice lines, and produce a folder of `.wav` files named by source ID.

Replace `<SOURCE GAME>` and `<TARGET CHARACTER>` before pasting.

---

## Prompt

> **Task: Extract voice lines from `<SOURCE GAME>` for use in an HD2 voice mod**
>
> I'm building a Helldivers 2 voice replacement mod. I need to extract voice lines from `<SOURCE GAME>`, ideally focused on the character `<TARGET CHARACTER>` but it's fine to extract everything and filter later.
>
> **Goal:** Produce a folder of `.wav` files named `<source_id>.wav` (where `<source_id>` is the numeric Wwise/FMOD/engine source ID — the same ID format used by community transcript spreadsheets for this game). I'll use these as the audio source for an HD2 mod.
>
> **What to do:**
>
> 1. **Identify the audio format and bundle layout.** Find where `<SOURCE GAME>` stores its voice line audio in the install directory. Common patterns: Wwise (`.bnk`/`.pck`), FMOD (`.bank`), Unity (`.bundle`/`.assets`), custom formats. Report the format and the relevant directory.
>
> 2. **Identify the right extraction toolchain.** Most likely candidates by format:
>    - **Wwise:** wwiser (https://github.com/bnnm/wwiser), DieselBundleViewer (for Diesel-engine games like PD2), Soundbank Editor by Hoppip
>    - **FMOD:** FMOD Bank Tools, fmod_bank_decryptor
>    - **Unity:** AssetRipper, UABE
>    - **Universal decode step:** vgmstream (https://vgmstream.org/downloads) — converts most game audio formats to `.wav`
>
> 3. **Install the tools** and document where you put them.
>
> 4. **Extract** all voice line audio from the relevant bundles. Focus on `<TARGET CHARACTER>` if you can identify their bundle/category, otherwise extract everything.
>
> 5. **Recover the source-ID → filename mapping.** This is the hardest step for Wwise games — stream filenames in the bundles are usually FNV hashes, NOT the IDs from community spreadsheets. Strategies:
>    - Check if the game ships a `SoundbankInfo.xml` (most don't)
>    - Run **wwiser** on the game's `.bnk` files in TXTP mode — it parses Event IDs and reconstructs the source-ID → stream-filename mapping
>    - Look for community-made ID lookup tables (search ModWorkshop, GameBanana, GitHub for "<game name> Wwise IDs")
>
> 6. **Decode to `.wav`** using vgmstream or whatever the format-appropriate tool is.
>
> 7. **Rename** outputs to `<source_id>.wav`. If your extraction produced extra metadata in filenames (like `<source_id>.english.wav` or `<source_id>.lang0.wav`), keep just the leading numeric ID.
>
> 8. **Validate** the result:
>    - Count: how many `.wav` files did you produce?
>    - Spot-check: open 5 random files in an audio player. Do they sound like the character speaking?
>    - Cross-reference: pick a known line from a community transcript spreadsheet (if one exists for this game), find its `.wav` by ID, confirm the audio matches the text.
>
> 9. **Report back with:**
>    - Format identified, bundle directory, tools used (with versions/links)
>    - Total `.wav` files produced and where they live
>    - Whether the source-ID mapping was reliable or guessed
>    - Any IDs you couldn't resolve
>    - Sample of 5 filenames + their inferred transcripts
>    - Any errors or weird format quirks
>
> **Important constraints:**
> - Don't modify the game install. Extract to a separate working folder.
> - If the extraction process is going to take more than 10 minutes, report progress incrementally so I know it hasn't hung.
> - If you hit a tool that requires a paid license or account signup, stop and ask before proceeding.
> - If there's no clean way to recover the source-ID → filename mapping, stop and tell me — we can fall back to manual transcription, but I want to know the situation first.
