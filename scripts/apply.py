"""
Apply HD2 voice replacement using hd2-audio-modder's core.py.

Reads matches_final.csv and a folder of .wem files (one per source_id), builds
an import dict mapping each .wem to the list of HD2 source IDs that should
play it, loads the target HD2 archive, and writes a .patch_N file.

Usage (Windows):
    python apply.py \
        --modder C:/path/to/hd2-audio-modder \
        --archive "C:/.../Helldivers 2/data/<archive_hash>" \
        --wems ./wems \
        --out ./out \
        --name chains_voice2

Pre-reqs:
- hd2-audio-modder cloned somewhere; pass its folder via --modder so we can
  import core.py from it.
- All .wem files named <source_id>.wem must exist in --wems.
- The HD2 archive that holds Helldiver Voice 2 audio must be passed via
  --archive. (TODO: this needs to be looked up from the HD2 sheet's "Audio"
  tab — see README.)
"""
import argparse, csv, sys
from collections import defaultdict
from pathlib import Path

def load_matches(csv_path):
    """Return {source_id: [hd2_id, ...]} from matches.csv, skipping rejected rows.

    Accepts either `source_id` or `source_id` as the source-game ID column name
    (older CSVs from the Chains-only mod use `source_id`)."""
    out = defaultdict(list)
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            status = row.get("status", "").strip().lower()
            if status in ("skip", "no_match", ""):
                continue
            source_id = (row.get("source_id") or row.get("source_id") or "").strip()
            hd2_id = row["hd2_id"].strip()
            if source_id and hd2_id:
                out[source_id].append(int(hd2_id))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modder", required=True, help="Path to hd2-audio-modder repo")
    ap.add_argument("--archive", required=True, help="Path to HD2 archive containing the target voice character's audio")
    ap.add_argument("--wems", required=True, help="Folder containing <source_id>.wem files")
    ap.add_argument("--matches", default="matches.csv")
    ap.add_argument("--out", default="out", help="Output folder for the .patch_N file")
    ap.add_argument("--name", default="voice_mod", help="Mod name")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    sys.path.insert(0, str(Path(args.modder).resolve()))
    try:
        from core import ModHandler  # type: ignore
    except ImportError as e:
        sys.exit(f"Could not import core.py from {args.modder}: {e}")

    matches = load_matches(args.matches)
    print(f"loaded {len(matches)} unique source_ids covering "
          f"{sum(len(v) for v in matches.values())} hd2 source ids")

    wems_dir = Path(args.wems)
    import_dict = {}
    missing = []
    for source_id, hd2_ids in matches.items():
        wem = wems_dir / f"{source_id}.wem"
        if not wem.exists():
            missing.append(source_id)
            continue
        import_dict[str(wem.resolve())] = hd2_ids

    if missing:
        print(f"WARNING: {len(missing)} source_ids have no .wem in {wems_dir}")
        for m in missing[:10]:
            print(f"  missing: {m}.wem")
        if len(missing) > 10:
            print(f"  ... and {len(missing) - 10} more")

    print(f"will import {len(import_dict)} wems -> "
          f"{sum(len(v) for v in import_dict.values())} hd2 sources")

    if args.dry_run:
        print("dry run, not modifying anything")
        return

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    handler = ModHandler.create_instance(None)
    handler.create_new_mod(args.name)
    mod = handler.get_active_mod()

    print(f"loading archive: {args.archive}")
    mod.load_archive_file(args.archive)

    print("importing wems...")
    mod.import_files(import_dict)

    print(f"writing patch to {out_dir}")
    mod.write_patch(str(out_dir.resolve()), args.name)

    print("done. drop the .patch_N file into HD2's data folder and launch the game.")

if __name__ == "__main__":
    main()
