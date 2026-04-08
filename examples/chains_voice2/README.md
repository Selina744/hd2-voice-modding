# Example: Helldiver Voice 2 → Payday 2 Chains

A real `matches.csv` from the first mod built with this toolkit. Replaces every Helldiver Voice 2 line in HD2 with a semantically/tonally similar line from Payday 2's Chains character.

## Stats
- **785 HD2 voice lines** mapped
- **244 unique Chains source IDs** used (some Chains lines replace multiple HD2 lines)
- **HD2 archive hash:** `b98c5b68db4cca84`
- **Source character:** Chains, from Payday 2's `regular_vox` and `robbers_mission_gen` voice tabs
- **Matching method:** sentence-transformers `all-MiniLM-L6-v2`, top-1 cosine similarity, no LLM rerank

## Column note

This CSV uses the legacy column name `pd_id` instead of `source_id`. `apply.py` accepts both, so it works as-is. If you fork this for a different mod, prefer `source_id` going forward.

## Using this example

To rebuild the patch from this CSV, you need:

1. The 244 PD2 Chains `.wav` files referenced in the `pd_id` column. These are **not included** in the repo (game audio, not redistributable). Extract them yourself from your PD2 install — see [`docs/EXTRACTING_VOICES.md`](../../docs/EXTRACTING_VOICES.md).
2. Wwise CLI + hd2-audio-modder installed per [`docs/BUILD_GUIDE.md`](../../docs/BUILD_GUIDE.md).
3. Run convert + apply with `--matches matches_final.csv` and `--archive .../b98c5b68db4cca84`.

## Building your own

To make a different mod (different HD2 character, different source game), don't fork this CSV — start from scratch with `scripts/match_voices.py`. See [`docs/MATCHING_VOICES.md`](../../docs/MATCHING_VOICES.md).
