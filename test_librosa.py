from torch.utils.data import Dataset, DataLoader
import torch
import librosa
import numpy as np

class OneTrackDataset(Dataset):
    def __init__(self, path):
        self.path = path

    def __len__(self):
        return 1

    def __getitem__(self, idx):
        y, sr = librosa.load(self.path, sr=22050)  # фиксируем sr для сети
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
        feat = np.concatenate([mfcc.mean(axis=1), mfcc.std(axis=1)]).astype(np.float32)  # (40,)
        return torch.from_numpy(feat)  # tensor shape [40]

ds = OneTrackDataset("data/raw/fma_small/fma_small/000/000002.mp3")
dl = DataLoader(ds, batch_size=1, num_workers=0)

batch = next(iter(dl))
print(batch.shape)  # ожидаем torch.Size([1, 40])
