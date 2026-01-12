from pathlib import Path
import argparse
import subprocess
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]

def run_script(script_path: Path, args: list[str] | None = None):
    """
    Запускает скрипт как: python <script_path> [args...]
    """
    cmd = [sys.executable, str(script_path)]
    if args:
        cmd += args

    print("\n▶ " + " ".join(cmd))
    subprocess.check_call(cmd, cwd=PROJECT_ROOT)

def main():
    parser = argparse.ArgumentParser(description="Prepare all processed data artifacts")
    parser.add_argument("--d", type=int, default=128, help="PCA dim for audio features")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--skip-validate", action="store_true", help="Skip validate_audio step")
    args = parser.parse_args()

    data_processed = PROJECT_ROOT / "data" / "processed"
    data_processed.mkdir(parents=True, exist_ok=True)

    # ВАЖНО: этот файл у тебя должен существовать заранее.
    # Его ты создаёшь на шаге "audio index" (available_audio_index.csv)
    audio_index = data_processed / "available_audio_index.csv"
    if not audio_index.exists():
        raise FileNotFoundError(
            f"Не найден {audio_index}\n"
            f"Сначала создай индекс аудио (track_id -> path) и сохрани его как available_audio_index.csv"
        )

    # Пути к твоим скриптам
    build_tracks = PROJECT_ROOT / "src" / "data" / "build_tracks.py"
    validate_audio = PROJECT_ROOT / "src" / "data" / "validate_audio.py"
    build_audio_features = PROJECT_ROOT / "src" / "data" / "build_audio_features.py"
    seed_interactions = PROJECT_ROOT / "src" / "data" / "seed_interactions.py"

    # 1) Собираем tracks.parquet (из tracks.csv + твоего available_audio_index.csv)
    run_script(build_tracks)

    # 2) Проверяем mp3 и сохраняем tracks_valid.parquet + bad_tracks.csv
    if not args.skip_validate:
        run_script(validate_audio)

    # 3) Собираем audio_features.parquet (PCA)
    run_script(build_audio_features, ["--d", str(args.d), "--seed", str(args.seed)])

    # 4) Генерим interactions.parquet (synthetic)
    run_script(seed_interactions, ["--seed", str(args.seed)])

    print("\n✅ DONE. Проверь папку: data/processed/")
    print("Ожидаемые файлы:")
    print("- tracks.parquet")
    print("- tracks_valid.parquet (если не пропускали validate)")
    print("- bad_tracks.csv (если не пропускали validate)")
    print("- audio_features.parquet")
    print("- interactions.parquet")

if __name__ == "__main__":
    main()
