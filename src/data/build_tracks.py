from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]


META_DIR = PROJECT_ROOT / "data" / "raw" / "fma_metadata" / "fma_metadata"
TRACKS_CSV = META_DIR / "tracks.csv"

AUDIO_INDEX = PROJECT_ROOT / "data" / "processed" / "available_audio_index.csv"
OUT_DIR = PROJECT_ROOT / "data" / "processed"
OUT_PATH = OUT_DIR / "tracks.parquet"

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1) audio index: track_id -> path (как у тебя: .../fma_small/fma_small/000/000002.mp3)
    idx = pd.read_csv(AUDIO_INDEX)
    idx = idx.reset_index(drop=True)
    idx["track_id"] = idx["track_id"].astype(int)

    # 2) tracks.csv: multi-header (2 строки заголовков), индекс = track_id
    if not TRACKS_CSV.exists():
        raise FileNotFoundError(f"Не найден файл: {TRACKS_CSV}")

    df = pd.read_csv(TRACKS_CSV, index_col=0, header=[0, 1])

    # 3) собираем нужные поля (track_id берём из индекса)
    out = pd.DataFrame({
        "track_id": df.index.astype(int),
        "title": df[("track", "title")].astype(str),
        "artist": df[("artist", "name")].astype(str),
        "genre_top": df[("track", "genre_top")],
        "duration": df[("track", "duration")],
        "listens": df[("track", "listens")],
    })

    # 4) фильтруем по тем, у кого реально есть mp3, и добавляем path
    out = out.reset_index(drop=True)

    out = out.merge(idx, on="track_id", how="inner")

    # 5) аккуратно чистим genre_top (иногда может быть NaN)
    out["genre_top"] = out["genre_top"].astype("string")
    out["genre_top"] = out["genre_top"].fillna("Unknown")

    # 6) приводим типы
    out["duration"] = pd.to_numeric(out["duration"], errors="coerce")
    out["listens"] = pd.to_numeric(out["listens"], errors="coerce")

    # 7) сохраняем
    out.to_parquet(OUT_PATH, index=False)

    print("✅ Saved:", OUT_PATH)
    print("Rows:", len(out))
    print("\nHead:")
    print(out.head(5).to_string(index=False))

if __name__ == "__main__":
    main()
