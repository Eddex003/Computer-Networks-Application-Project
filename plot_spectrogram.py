import librosa, librosa.display
import matplotlib.pyplot as plt
import numpy as np

y, sr = librosa.load("message.wav", sr=None)
S = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)

plt.figure(figsize=(12, 4))
librosa.display.specshow(S, sr=sr, x_axis="time", y_axis="hz")
plt.ylim(0, 4000)
plt.colorbar(format="%+2.0f dB")
plt.title("FSK message: 1200 Hz = 0, 2200 Hz = 1, 3000 Hz = preamble")
plt.tight_layout()
plt.show()