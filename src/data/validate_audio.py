from pathlib import Path
import pandas as pd
import librosa
from tqdm import tqdm

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRACKS_PATH = PROJECT_ROOT / "data" / "processed" / "tracks.parquet"
OUT_DIR = PROJECT_ROOT / "data" / "processed"

MIN_DURATION_SEC = 20.0
SAMPLE_RATE = 22050

def main():
    df = pd.read_parquet(TRACKS_PATH)

    bad_rows = []
    good_indices = []

    print("Checking audio files...")

    for idx, row in tqdm(df.iterrows(), total=len(df)):
        path = Path(row["path"])

        if not path.exists():
            bad_rows.append({
                "track_id": row["track_id"],
                "path": str(path),
                "reason": "file_not_found"
            })
            continue

        try:
            y, sr = librosa.load(path, sr=SAMPLE_RATE, mono=True)
            duration = len(y) / sr

            if duration < MIN_DURATION_SEC:
                bad_rows.append({
                    "track_id": row["track_id"],
                    "path": str(path),
                    "reason": f"too_short_{duration:.2f}s"
                })
                continue

            good_indices.append(idx)

        except Exception as e:
            bad_rows.append({
                "track_id": row["track_id"],
                "path": str(path),
                "reason": f"librosa_error: {type(e).__name__}"
            })

    good_df = df.loc[good_indices].reset_index(drop=True)
    bad_df = pd.DataFrame(bad_rows)

    # сохраняем
    good_path = OUT_DIR / "tracks_valid.parquet"
    bad_path = OUT_DIR / "bad_tracks.csv"

    good_df.to_parquet(good_path, index=False)
    bad_df.to_csv(bad_path, index=False, encoding="utf-8")

    print("\n✅ Validation finished")
    print(f"Valid tracks: {len(good_df)}")
    print(f"Bad tracks: {len(bad_df)}")
    print(f"Saved valid tracks to: {good_path}")
    print(f"Saved bad tracks to: {bad_path}")

if __name__ == "__main__":
    main()
