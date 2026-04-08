# Extracting Voice Lines from a Source Game

How to get a folder of `.wav` files (named by source ID) from a game you want to use as the audio source for an HD2 voice mod.

This step is **per-game** — every game packs audio differently. This guide covers general strategies and points at known-working tools. The end goal in every case is the same:

```
wavs/
├── <source_id>.wav
├── <source_id>.wav
└── ...
```

Where `<source_id>` is a stable numeric or string identifier you can also reference from a CSV mapping line text → ID.

## General workflow

1. **Find the audio bundle/archive format** the game uses (Wwise `.bnk`/`.pck`, FMOD `.bank`, Unity `.bundle`, custom Diesel/UE4 paks, etc.).
2. **Find an extractor** for that format (vgmstream, Diesel Bundle Viewer, Unity Asset Bundle Extractor, FMOD Bank Tools, ww2ogg, etc.).
3. **Extract everything** to raw audio (`.stream`, `.wem`, `.fsb`, etc.).
4. **Convert to `.wav`** with vgmstream or similar.
5. **Find or build a sound-ID → filename mapping** so you can correlate lines to a transcript spreadsheet. For Wwise games this often means parsing `.bnk` files with `wwiser`.
6. **Rename** the `.wav` files to `<source_id>.wav` matching the IDs in your transcript source.

## Tools that come up a lot

| Tool | Purpose | URL |
|---|---|---|
| **vgmstream** | Universal video game audio decoder. Reads `.stream`, `.wem`, `.fsb`, `.adx`, hundreds more. Outputs `.wav`. | https://vgmstream.org/downloads |
| **wwiser** | Wwise `.bnk` parser. Reconstructs Event ID → stream filename mappings via TXTP dumps. | https://github.com/bnnm/wwiser |
| **wwiser-utils NAMES.md** | Docs for how Wwise IDs/names get recovered. | https://github.com/bnnm/wwiser-utils/blob/master/doc/NAMES.md |
| **Audacity / ffmpeg** | Format conversion, normalization, batch processing. | https://www.audacityteam.org / https://ffmpeg.org |

## Game-specific notes

### Payday 2 (Wwise + Diesel engine)
- Audio lives in `<install>\assets\soundbanks\streamed\` packed inside Diesel bundles
- **DieselBundleViewer** extracts `.stream` files from bundles
- **vgmstream** decodes `.stream` → `.wav`
- **Soundbank Editor** by Hoppip — https://modworkshop.net/mod/30139 — alternate extractor for `.bnk`-embedded streams
- Stream filenames are FNV hashes, NOT the IDs from the community sheet — you need wwiser or community-built ID lookup tables to correlate
- Community Wwise IDs reference: "PAYDAY 2 Wwise IDs" by Javgarag — https://modworkshop.net/mod/53326
- A pre-extracted PD2 voice line dump exists on Google Drive but is incomplete — extracting from your local install is more reliable
- Per-character sheet (line text + ID): https://docs.google.com/spreadsheets/d/196bzO0M-VAmtjd7V2MT2I0r3ELik4BTL8SGZDFFAZvA/

### Other Wwise games (general)
- Look for `.bnk` and `.pck` files in the install directory
- Extract `.bnk` → individual `.wem` with a tool like Bnk Editor or rawcat
- Decode `.wem` → `.wav` via vgmstream (rename to `.wem` first if needed; vgmstream auto-detects)
- For ID mapping, run wwiser on the `.bnk` files in TXTP mode

### FMOD games (e.g. some Unity games)
- Audio in `.bank` files
- **FMOD Bank Tools** / **fmod_bank_decryptor** can extract
- Decode `.fsb` → `.wav` with vgmstream

### Unity games (non-FMOD)
- **AssetRipper** or **UABE (Unity Asset Bundle Extractor)** to pull audio out of `.bundle`/`.assets` files
- Outputs are usually already `.wav` or `.ogg`

## Letting an AI agent handle the heavy lifting

Extraction is fiddly and game-specific — a great fit for delegating to an AI agent on the machine that has the source game installed. See [`prompts/extract_voice_lines.md`](../prompts/extract_voice_lines.md) for a ready-to-paste prompt template that walks an AI through the extraction process.

## Validating an extraction

Once you have a folder of `.wav` files, sanity-check before matching:

1. **Spot-check 5–10 random files** — open them in any audio player. They should sound like the character speaking, not silence/noise.
2. **Confirm IDs match your transcript source** — pick a known line from the transcript spreadsheet, find its `.wav` by ID, listen, confirm it matches the text.
3. **Count files vs. expected count** — if the transcript says ~2000 Chains lines exist and you have 12, something went wrong.

If validation passes, you're ready for the matching step ([`MATCHING_VOICES.md`](MATCHING_VOICES.md)).
