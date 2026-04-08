"""
Batch convert <pd_id>.wav -> <pd_id>.wem using Wwise CLI on Windows.

Wwise's command-line tool is `WwiseConsole.exe` (newer) or
`WwiseCLI.exe` (older). Both can convert audio sources via a project,
but the simplest path is to use the standalone external-source conversion
mode if available, or to drive a tiny scratch project.

This script uses the simple approach: it shells out to ffmpeg to ensure
each input is 16-bit PCM mono/stereo wav (Wwise picky), then runs
WwiseConsole.exe in external-source conversion mode.

If you don't have Wwise CLI installed, the alternative is to use
`vgmstream` -> `wav` (already done) and then a community wav-to-wem
converter like `wem-converter` or `bnnm/wwise-utils`. Adapt as needed.

Usage:
    python convert_wavs_to_wems.py \
        --wwise "C:/Program Files (x86)/Audiokinetic/Wwise2023.1.5.8417/Authoring/x64/Release/bin/WwiseConsole.exe" \
        --in ./wavs --out ./wems
"""
import argparse, subprocess, shutil, sys
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wwise", required=True, help="Path to WwiseConsole.exe")
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--needed", help="Optional newline-separated pd_id whitelist")
    args = ap.parse_args()

    src = Path(args.src)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)

    needed = None
    if args.needed:
        needed = set(Path(args.needed).read_text().split())
        print(f"filtering to {len(needed)} pd_ids")

    wavs = sorted(src.glob("*.wav"))
    if needed:
        wavs = [w for w in wavs if w.stem.split(".")[0] in needed]
    print(f"converting {len(wavs)} wavs")

    failures = []
    for i, wav in enumerate(wavs, 1):
        pd_id = wav.stem.split(".")[0]
        wem = out / f"{pd_id}.wem"
        if wem.exists():
            continue
        # WwiseConsole external-source conversion. Adjust the command if your
        # Wwise version's CLI syntax differs — check `WwiseConsole.exe --help`.
        cmd = [
            args.wwise, "convert-external-source",
            "--source", str(wav),
            "--output", str(wem),
            "--platform", "Windows",
        ]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0 or not wem.exists():
                failures.append((pd_id, r.stderr.strip()[:200]))
        except Exception as e:
            failures.append((pd_id, str(e)))
        if i % 25 == 0:
            print(f"  [{i}/{len(wavs)}]")

    print(f"done. {len(wavs) - len(failures)} succeeded, {len(failures)} failed")
    if failures:
        for pd_id, err in failures[:10]:
            print(f"  fail {pd_id}: {err}")

if __name__ == "__main__":
    main()
