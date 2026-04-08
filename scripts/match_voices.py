"""
Build a matches.csv mapping HD2 voice line IDs to source-game voice line IDs
using sentence-transformer embeddings.

Inputs:
    --hd2 PATH      CSV with columns `id, text` for the HD2 voice character
                    you want to replace (e.g. Helldiver Voice 2 lines).
    --source PATH   CSV with columns `id, text` for the source-game voice
                    lines you want to replace HD2 lines with (e.g. PD2
                    Chains lines).

Output:
    --out PATH      matches.csv with columns:
                    hd2_id, hd2_text, source_id, source_text, score, status

The `status` column starts as `reviewed` for every row. Set it to `skip`
in a spreadsheet for any rows you want to exclude when applying the patch.

Strategy:
    1. Encode every HD2 line and every source line with a sentence-transformer
       model (default: all-MiniLM-L6-v2).
    2. For each HD2 line, find the top-1 source line by cosine similarity.
    3. Write the matches CSV.

Usage:
    pip install sentence-transformers pandas
    python match_voices.py --hd2 hd2_voice2.csv --source chains.csv --out matches.csv

Both input CSVs must have a header row with at least `id` and `text` columns.
"""
import argparse, csv, sys
from pathlib import Path

def load_csv(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("id") and r.get("text"):
                rows.append((r["id"].strip(), r["text"].strip()))
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hd2", required=True, help="CSV of HD2 lines (id, text)")
    ap.add_argument("--source", required=True, help="CSV of source-game lines (id, text)")
    ap.add_argument("--out", required=True, help="Output matches.csv")
    ap.add_argument("--model", default="all-MiniLM-L6-v2",
                    help="sentence-transformers model name")
    ap.add_argument("--top-k", type=int, default=1,
                    help="how many candidates per HD2 line (default 1)")
    args = ap.parse_args()

    try:
        from sentence_transformers import SentenceTransformer, util
    except ImportError:
        sys.exit("sentence-transformers not installed. "
                 "Run: pip install sentence-transformers")

    hd2 = load_csv(args.hd2)
    src = load_csv(args.source)
    print(f"loaded {len(hd2)} HD2 lines, {len(src)} source lines")
    if not hd2 or not src:
        sys.exit("empty input")

    print(f"loading model {args.model}...")
    model = SentenceTransformer(args.model)

    print("encoding...")
    hd2_emb = model.encode([t for _, t in hd2], convert_to_tensor=True,
                            show_progress_bar=True)
    src_emb = model.encode([t for _, t in src], convert_to_tensor=True,
                            show_progress_bar=True)

    print("matching...")
    sim = util.cos_sim(hd2_emb, src_emb)  # [hd2 x src]
    top = sim.topk(args.top_k, dim=1)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hd2_id", "hd2_text", "source_id", "source_text", "score", "status"])
        for i, (hid, htext) in enumerate(hd2):
            for k in range(args.top_k):
                j = int(top.indices[i][k])
                score = float(top.values[i][k])
                sid, stext = src[j]
                w.writerow([hid, htext, sid, stext, f"{score:.4f}", "reviewed"])

    print(f"wrote {args.out}")

if __name__ == "__main__":
    main()
