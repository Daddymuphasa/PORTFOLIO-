import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
DOWNLOADS = Path(r'C:\Users\DADDY MUPHASA\Downloads')
C = DOWNLOADS / 'PAPAGEDON-Vision-Demo better.mp4'
B = DOWNLOADS / '2026-10-16 19-28-16.mp4'

samples = [('C', C, t) for t in (8, 16, 30, 42, 56, 70, 84, 98, 110, 126, 140, 154)]
samples += [('B', B, t) for t in (124, 142, 160, 176, 182, 196)]
sheet = Image.new('RGB', (1800, 210 * 6), (7, 11, 10))
d = ImageDraw.Draw(sheet)
for i, (name, path, t) in enumerate(samples):
    out = ROOT / f'inspect-{name}-{t}.png'
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', str(t), '-i', str(path), '-frames:v', '1', str(out)], check=True)
    im = Image.open(out).convert('RGB')
    panel = im.crop((25, 870, 650, 1068)).resize((600, 190))
    x, y = (i % 3) * 600, (i // 3) * 210
    sheet.paste(panel, (x, y + 20))
    d.text((x + 8, y + 4), f'{name} {t}s / lower-left controls', fill='white')
sheet.save(ROOT / 'control-labels.jpg', quality=93)

with wave.open(str(ROOT / 'gravity-analysis.wav')) as f:
    sr = f.getframerate()
    audio = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').astype(float) / 32768
hop = 220
count = len(audio) // hop
blocks = audio[:count * hop].reshape(count, hop)
energy = np.sqrt(np.mean(blocks * blocks, axis=1))
onset = np.maximum(0, np.diff(energy, prepend=energy[0]))
rate = sr / hop
scores = []
for bpm in np.arange(90, 151, .25):
    lag = round(rate * 60 / bpm)
    score = np.dot(onset[lag:], onset[:-lag])
    scores.append((score, bpm))
print('Tempo candidates:', sorted(scores, reverse=True)[:8])
print('Five-second energy:', [(i, round(float(np.sqrt(np.mean(audio[i * sr:(i + 5) * sr] ** 2))), 3)) for i in range(0, 125, 5)])
