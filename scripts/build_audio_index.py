from __future__ import annotations

import re
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AUDIO_ROOT = PROJECT_ROOT / "data" / "raw" / "fma_small"
OUT_DIR = PROJECT_ROOT / "data" / "processed"

MP3_PATTERN = re.compile(r"(\d+)\.mp3$", re.IGNORECASE)

def extract_track_id_from_filename(filename: str) -> int | None:
    """
    '000002.mp3' -> 2
    Returns None if filename doesn't match expected pattern.
    """
    m = MP3_PATTERN.search(filename)
    if not m:
        return None
    return int(m.group(1))  # int("000002") -> 2

def main() -> None:
    if not AUDIO_ROOT.exists():
        raise FileNotFoundError(f"Audio root not found: {AUDIO_ROOT}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Найдём ВСЕ mp3 внутри data/raw/fma_small (включая вложенную fma_small/fma_small, если она есть)
    mp3_paths = sorted(AUDIO_ROOT.rglob("*.mp3"))
    if not mp3_paths:
        raise RuntimeError(
            f"No .mp3 files found under {AUDIO_ROOT}. "
            f"Check that fma_small is unpacked correctly."
        )

    rows = []
    bad_names = 0
    for p in mp3_paths:
        tid = extract_track_id_from_filename(p.name)
        if tid is None:
            bad_names += 1
            continue
        rows.append({"track_id": tid, "path": str(p.as_posix())})

    if not rows:
        raise RuntimeError("Found mp3 files but couldn't parse any track_id from filenames.")

    df = pd.DataFrame(rows).drop_duplicates(subset=["track_id"])

    # На всякий: сортируем по id
    df = df.sort_values("track_id").reset_index(drop=True)

    # Сохраняем индекс (удобно для следующих шагов)
    index_csv = OUT_DIR / "available_audio_index.csv"
    df.to_csv(index_csv, index=False, encoding="utf-8")

    # Сохраняем только список id
    ids_txt = OUT_DIR / "available_track_ids.txt"
    ids_txt.write_text("\n".join(map(str, df["track_id"].tolist())) + "\n", encoding="utf-8")

    print("✅ Audio index built")
    print(f"Audio root: {AUDIO_ROOT}")
    print(f"MP3 found: {len(mp3_paths)}")
    print(f"Unique track_ids: {df['track_id'].nunique()}")
    if bad_names:
        print(f"⚠️ Filenames not matching pattern '*.mp3': {bad_names}")
    print(f"Saved: {index_csv}")
    print(f"Saved: {ids_txt}")

    # Быстрая sanity-check информация
    print("\nSample (first 5):")
    print(df.head(5).to_string(index=False))

if __name__ == "__main__":
    main()
