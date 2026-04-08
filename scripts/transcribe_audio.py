"""
Batch-transcribe a folder of .wav files using faster-whisper, and copy them
to an output folder with filenames shaped like:

    <id>.english <rough transcript>.wav

Useful for manually reviewing voice line dumps where filenames are just
numeric IDs and you want to see what each line says without listening to
each file individually.

Usage:
    pip install faster-whisper
    python transcribe_audio.py --in ./wavs --out ./labeled

Options:
    --model         tiny.en | base.en | small.en | medium.en (default: base.en)
    --limit N       transcribe only the first N files (for piloting)
    --pattern GLOB  glob pattern for input wavs (default: *.wav)

Throughput on CPU int8: ~0.5 files/sec on base.en, ~1.5 files/sec on tiny.en.
"""
import argparse, re, shutil, sys, time
from pathlib import Path

BAD = re.compile(r'[\\/:*?"<>|\x00-\x1f]')

def sanitize(text: str, max_len: int = 120) -> str:
    text = text.strip().strip(".,!?;:")
    text = BAD.sub("", text)
    text = re.sub(r"\s+", " ", text)
    return text[:max_len].strip()

def extract_id(name: str) -> str:
    """Extract a leading numeric ID from a filename like 12345.english.wav -> 12345."""
    m = re.match(r"(\d+)", name)
    return m.group(1) if m else Path(name).stem

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True, help="Folder of .wav files")
    ap.add_argument("--out", required=True, help="Output folder for labeled copies")
    ap.add_argument("--model", default="base.en")
    ap.add_argument("--pattern", default="*.wav")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper not installed. Run: pip install faster-whisper")

    src = Path(args.src)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    wavs = sorted(src.glob(args.pattern))
    if args.limit:
        wavs = wavs[:args.limit]
    print(f"loading model {args.model}...", flush=True)
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    print(f"transcribing {len(wavs)} files", flush=True)

    manifest = out / "manifest.tsv"
    t0 = time.time()
    with manifest.open("w") as mf:
        mf.write("id\ttranscript\n")
        for i, w in enumerate(wavs, 1):
            sid = extract_id(w.name)
            try:
                segments, _ = model.transcribe(str(w), language="en",
                                               beam_size=1, vad_filter=True)
                text = " ".join(s.text for s in segments).strip()
            except Exception as e:
                text = f"[ERR {e}]"
            clean = sanitize(text) or "[silent]"
            mf.write(f"{sid}\t{clean}\n")
            mf.flush()
            shutil.copy2(w, out / f"{sid}.english {clean}.wav")
            if i % 10 == 0 or i == len(wavs):
                rate = i / (time.time() - t0)
                eta = (len(wavs) - i) / rate if rate > 0 else 0
                print(f"[{i}/{len(wavs)}] {rate:.1f}/s eta={eta:.0f}s  "
                      f"{sid} -> {clean[:60]}", flush=True)

    print(f"done in {time.time()-t0:.0f}s -> {out}")

if __name__ == "__main__":
    main()
