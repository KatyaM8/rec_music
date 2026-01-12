from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import argparse

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FEATS_PATH = PROJECT_ROOT / "data" / "processed" / "audio_features.parquet"
OUT_PATH = PROJECT_ROOT / "data" / "processed" / "interactions.parquet"

N_USERS = 200
LIKES_PER_USER = 30
SIMILAR_PER_LIKE = 10
SEED = 42

def main(seed: int):
    rng = np.random.default_rng(seed)

    feats = pd.read_parquet(FEATS_PATH)
    track_ids = feats["track_id"].values
    X = feats.drop(columns=["track_id"]).values

    # считаем сходство треков
    sim = cosine_similarity(X)

    interactions = []

    for u in range(N_USERS):
        user_id = f"user_{u}"

        liked_idx = rng.choice(len(track_ids), size=LIKES_PER_USER, replace=False)

        for idx in liked_idx:
            # сам трек
            interactions.append((user_id, track_ids[idx], 1.0))

            # похожие треки
            sims = sim[idx]
            similar_idx = np.argsort(sims)[-SIMILAR_PER_LIKE-1:-1]

            for j in similar_idx:
                interactions.append((user_id, track_ids[j], 0.7))

    df = pd.DataFrame(
        interactions,
        columns=["user_id", "track_id", "weight"]
    )

    # агрегируем дубликаты
    df = df.groupby(["user_id", "track_id"], as_index=False)["weight"].sum()

    df.to_parquet(OUT_PATH, index=False)

    print("✅ Saved:", OUT_PATH)
    print("Users:", df.user_id.nunique())
    print("Interactions:", len(df))
    print(df.head(1700))
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    df = pd.read_parquet(PROJECT_ROOT / "data/processed/interactions.parquet")

    print(df["weight"].value_counts().head(20))
    print("Min:", df["weight"].min(), "Max:", df["weight"].max())

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    main(args.seed)