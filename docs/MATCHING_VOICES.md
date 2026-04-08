# Matching HD2 Voice Lines to Source Game Voice Lines

How to build a `matches.csv` mapping HD2 voice line IDs to replacement voice line IDs from a source game.

## Inputs you need

Two CSVs, each with columns `id` and `text`:

### 1. HD2 lines (`hd2_voice2.csv`)

Voice line IDs and transcripts for the HD2 character you want to replace.

Source: HD2 community sheet — https://docs.google.com/spreadsheets/d/1oQys_OI5DWou4GeRE3mW56j7BIi4M7KftBIPAl1ULFw/

Go to the `Audio Transcriptions` tab. It's a wide layout with 17 column-pairs side by side, one per character/voice. Each pair has `File ID, Transcription`.

Known column letters (subject to community-sheet drift):
- Helldiver Voice 1: column A
- **Helldiver Voice 2: column AS**
- Helldiver Voice 3, 4, etc.: other columns
- Pelican-1, Brasch, Eagle-1, Democracy Officer, etc.: other columns

You may need to look at the live sheet to confirm which column is which character. Export just that character's column-pair and reformat to:

```csv
id,text
7478133427406397818,a little shot of liberty
11710983654341001658,(gnome)OO MY LEGS!
...
```

### 2. Source-game lines (`source.csv`)

Voice line IDs and transcripts for the character/voice in your source game.

For Payday 2: https://docs.google.com/spreadsheets/d/196bzO0M-VAmtjd7V2MT2I0r3ELik4BTL8SGZDFFAZvA/ — pull rows from `regular_vox` and `robbers_mission_gen` tabs, filter to your target character, reformat to `id,text`.

For other games: find a community transcripts spreadsheet, or transcribe the audio yourself with `scripts/transcribe_audio.py`.

## Running the match

```bash
pip install sentence-transformers
python scripts/match_voices.py \
  --hd2 hd2_voice2.csv \
  --source source.csv \
  --out matches.csv
```

This:
1. Encodes every line on both sides with `sentence-transformers/all-MiniLM-L6-v2`
2. Finds the top-1 source line per HD2 line by cosine similarity
3. Writes `matches.csv` with `hd2_id, hd2_text, source_id, source_text, score, status`

Every row starts with `status = reviewed`. You'll edit this in the next step.

### Options
- `--top-k 3` — write top 3 candidates per HD2 line instead of top 1 (useful if you want to manually pick the best)
- `--model all-mpnet-base-v2` — slower but better embedding quality

## Reviewing the matches

Open `matches.csv` in a spreadsheet. Sort by `score` ascending — the lowest-scoring rows are the most likely to be bad picks. Walk through them top to bottom and:

- **Set `status = skip`** for rows where the source line doesn't fit
- **Edit `source_id` + `source_text`** to point at a different source line if you have a better one in mind
- **Leave good rows alone** — they stay `reviewed`

Sanity-check the high-scoring matches too — sometimes the embedding model picks something semantically close but tonally wrong (a calm "got it" replacing a panicked "GOT IT!").

### Letting an AI agent help with review

For large CSVs (hundreds of rows), reviewing every match by hand is tedious. See [`prompts/review_matches.md`](../prompts/review_matches.md) for a prompt that walks an AI through reviewing a `matches.csv` and flagging suspicious picks.

## Validating before building the patch

Before running `apply.py`:

1. **Confirm every non-skipped `source_id` has a matching `<source_id>.wav`** in your `wavs/` folder. The dry-run mode of `apply.py` will tell you if any are missing.
2. **Re-check `hd2_id` values** correspond to lines that actually exist in the HD2 archive you plan to load. If you mixed columns from the community sheet, you may have IDs from the wrong character.
3. **Spot-check 10 random rows** — listen to the source `.wav` and confirm it actually matches the `source_text` (catches ID-mismatch bugs from the extraction step).

If all that passes, follow [`BUILD_GUIDE.md`](BUILD_GUIDE.md) to generate the patch.
