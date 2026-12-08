"""test_loopback.py - test the modem with no speaker or mic: encode -> WAV -> decode."""
import numpy as np
from scipy.io import wavfile
import modem

message = "Hello, networks class!"

# 1. Sender: text -> audio, saved as a WAV file (you can play it to hear it)
audio = modem.modulate(message)
wavfile.write("message.wav", modem.FS, audio)
print(f"Wrote message.wav ({len(audio) / modem.FS:.1f} s)")

# 2. Fake a real channel: random silence before the message + background noise
rng = np.random.default_rng()
_, received = wavfile.read("message.wav")
received = np.concatenate([np.zeros(rng.integers(0, modem.FS)), received])
received = received + rng.normal(0, 0.3, len(received))

# 3. Receiver: audio -> bits -> text
bits, text = modem.demodulate(received)
print("Sent:    ", message)
print("Received:", text)
print("Match!" if text == message else "Mismatch")