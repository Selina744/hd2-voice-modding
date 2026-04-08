# AI Prompt — Review a matches.csv

Use this prompt with an AI agent to walk through a `matches.csv` and flag suspicious picks. The agent reads the CSV, evaluates each row's HD2 line vs the proposed source-game replacement, and produces a list of rows to flip to `status=skip` or replace.

This is most useful for **post-embedding-match review** — the embedding model gives you a starting point, and an LLM reviewing the text pairs catches semantic/tonal mismatches that pure cosine similarity misses.

---

## Prompt

> **Task: Review a voice line match CSV and flag bad picks**
>
> I have a `matches.csv` produced by semantic embedding matching. Each row maps an HD2 voice line to a proposed replacement voice line from another game. The embedding model gets most of them right but some picks are bad — wrong tone, wrong context, semantically close but tonally opposite, etc.
>
> **Inputs:**
> - `matches.csv` at `<path>` — columns: `hd2_id, hd2_text, source_id, source_text, score, status`
> - HD2 character context: replacing `<HD2 CHARACTER>` lines (e.g. "Helldiver Voice 2 — a generic combat voice in a satirical fascist sci-fi shooter")
> - Source character context: with `<SOURCE CHARACTER>` lines (e.g. "Chains from Payday 2 — a heister, generally calm but escalates in combat")
>
> **What to do:**
>
> 1. Read the CSV. Note total row count.
>
> 2. For each row, evaluate whether the source line is a good replacement for the HD2 line. Consider:
>    - **Semantic match:** does the source line convey roughly the same idea?
>    - **Tonal match:** is the source line's emotional register (calm/shouting/joking/serious) appropriate for the HD2 context?
>    - **Length match:** is the source line wildly longer or shorter than the HD2 line? (Voice mods sound weird when a 1-word HD2 line gets replaced with a 5-second monologue.)
>    - **Context match:** does the source line make sense in HD2's setting? (A line referencing "the bank" or "the heist" probably doesn't work for combat callouts in a sci-fi shooter.)
>    - **Reusability:** if the same HD2 line appears multiple times, the same source line is fine — don't flag duplicates as problems.
>
> 3. Categorize each row:
>    - **KEEP** — good or acceptable match
>    - **SKIP** — bad match, should be excluded (set `status=skip`)
>    - **REPLACE** — bad match, but you have a better source line in mind from elsewhere in the source game's catalog (suggest the new `source_id` and `source_text` if you can)
>
> 4. **Output a review report** as a TSV with columns: `hd2_id, decision, reason, suggested_source_id, suggested_source_text`. Only include rows where decision is SKIP or REPLACE — don't list every KEEP row.
>
> 5. **Summary at the top:**
>    - Total rows
>    - How many KEEP / SKIP / REPLACE
>    - Top 5 worst picks with their reasons
>
> **Important:**
> - Be selective with SKIP — it's better to keep a slightly off match than to leave gaps in voice coverage. Only skip if the line would actively break immersion or sound jarring.
> - Don't suggest REPLACE unless you actually have a specific better source line in mind. Vague "find something better" suggestions aren't useful.
> - If the CSV is huge (>500 rows), do it in batches and report progress.
> - Report rows in CSV row order so I can find them easily when applying your suggestions.
>
> After I review your report I'll edit the CSV manually and re-run the patch builder.
