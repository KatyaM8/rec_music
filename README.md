## Как запустить проект и собрать данные (с нуля)

В репозитории **нет аудиофайлов** и **нет готовых `.parquet`** — они слишком большие.  
Вы загружаете датасет FMA у себя локально и запускаете сборку данных одной командой.

---

# Что лежит в GitHub, а что нет

✅ **В репозитории есть:**
- весь код (`src/`)
- структура папок (`data/raw/`, `data/processed/`)
- пример `.gitignore`
- инструкция (этот README)

❌ **В репозитории НЕ будет:**
- `data/raw/fma_small/...` (mp3)
- `data/raw/fma_metadata/...` (архивы/распаковка датасета)
- `data/processed/*.parquet`
- `data/processed/available_audio_index.csv` (у всех разные пути к mp3)

---

# 0) Клонировать репозиторий

```bash
git clone <ССЫЛКА_НА_ВАШ_РЕПОЗИТОРИЙ>
cd rec_music
```
# 1) Создать и активировать виртуальное окружение

Windows (PowerShell):
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Windows (Git Bash):
```bash
python -m venv venv
source venv/Scripts/activate
```

macOS / Linux:
```bash
python -m venv venv
source venv/bin/activate
```

Установить зависимости:
```bash
pip install -U pip
pip install pandas numpy scikit-learn librosa tqdm pyarrow
```

# 3) Скачать датасет FMA (metadata + small audio)

Мы используем:
fma_metadata.zip (tracks.csv, features.csv)
fma_small.zip (8000 mp3 по ~30 секунд)

Скачать можно с официального источника FMA (репозиторий mdeff/fma).

После скачивания у вас должны быть 2 файла:

fma_metadata.zip
fma_small.zip

## 3) Распаковать датасет в правильные места
# 3.1 Метаданные (обязательно в структуру проекта)

Распакуйте fma_metadata.zip так, чтобы получилось:
```bash
rec_music/
└── data/
    └── raw/
        └── fma_metadata/
            └── fma_metadata/
                ├── tracks.csv
                └── features.csv
```

✅ Важно: tracks.csv и features.csv должны реально лежать именно тут:

data/raw/fma_metadata/fma_metadata/tracks.csv

data/raw/fma_metadata/fma_metadata/features.csv

# 3.2 Аудио 

fma_small можно распаковать:
внутрь проекта (rec_music/data/raw/fma_small/...)


Главное: чтобы у вас в итоге существовали mp3 вида:
.../fma_small/fma_small/000/000002.mp3
.../fma_small/fma_small/145/145059.mp3


# 4) Создать индекс аудиофайлов (обязательно)

Поскольку у всех разное расположение fma_small, мы используем файл-индекс:

Создайте файл:
data/processed/available_audio_index.csv


Формат, который там будет лежать:
track_id,path
2,D:/datasets/fma_small/fma_small/000/000002.mp3
5,D:/datasets/fma_small/fma_small/000/000005.mp3
10,D:/datasets/fma_small/fma_small/000/000010.mp3


track_id — число из названия файла (например 000002.mp3 → 2)
path — абсолютный путь до mp3

⚠️ Этот файл НЕ коммитится в GitHub (у всех разные пути).

# 5) Запустить сборку данных одной командой

Запускать из корня проекта (rec_music/):
```bash
python src/data/prepare_data.py --d 128 --seed 42
```

Где:

--d — размерность аудио-фичей после PCA (обычно 128)

--seed — фиксируем, чтобы у всех результат был воспроизводим

# 6) Что должно получиться в конце

После успешного запуска появятся файлы:

```bash
data/processed/
├── tracks.parquet
├── tracks_valid.parquet
├── audio_features.parquet
└── interactions.parquet
```

Что это:

tracks.parquet — треки + метаданные + путь к mp3

tracks_valid.parquet — треки, которые реально читаются (без битых mp3)

audio_features.parquet — числовые векторы признаков треков (PCA до D)

interactions.parquet — синтетические пользователь–трек взаимодействия для старта (offline)