from pathlib import Path
import pandas as pd
import numpy as np
import argparse

from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

PROJECT_ROOT = Path(__file__).resolve().parents[2]

META_DIR = PROJECT_ROOT / "data" / "raw" / "fma_metadata" / "fma_metadata"
FEATURES_CSV = META_DIR / "features.csv"

TRACKS_VALID = PROJECT_ROOT / "data" / "processed" / "tracks_valid.parquet"
OUT_DIR = PROJECT_ROOT / "data" / "processed"
OUT_PATH = OUT_DIR / "audio_features.parquet"

D = 128
SEED = 42

def main(d: int, seed: int):
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1) Берём список валидных треков (после проверки битых mp3)
    tracks = pd.read_parquet(TRACKS_VALID)
    valid_ids = set(tracks["track_id"].astype(int).tolist())

    # 2) Читаем features.csv (у него 3 строки заголовков)
    feats = pd.read_csv(FEATURES_CSV, index_col=0, header=[0, 1, 2])
    feats.index = feats.index.astype(int)

    # 3) Оставляем только треки, которые реально есть у нас в fma_small и валидны
    feats = feats.loc[feats.index.intersection(valid_ids)].copy()

    # 4) Делаем плоские названия колонок и берём только числа
    feats.columns = ["__".join(map(str, c)) for c in feats.columns]
    X = feats.select_dtypes(include=[np.number]).fillna(0.0)

    # 5) Стандартизация (чтобы фичи были одного масштаба)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X.values)

    # 6) PCA до D=128 (уменьшаем размерность, быстрее для рекомендаций)
    pca = PCA(n_components=d, random_state=seed)
    Z = pca.fit_transform(Xs)

    # 7) Сохраняем (track_id + 128 чисел)
    out = pd.DataFrame(Z, columns=[f"f_{i}" for i in range(d)])
    out.insert(0, "track_id", X.index.values)

    out.to_parquet(OUT_PATH, index=False)

    print("✅ Saved:", OUT_PATH)
    print("Rows:", len(out), "Dim:", d)
    print("Explained variance (sum):", float(pca.explained_variance_ratio_.sum()))
    print(out.head(3).to_string(index=False))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--d", type=int, default=128)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    main(args.d, args.seed)
