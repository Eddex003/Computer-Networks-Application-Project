"""modem.py - the physical layer: text <-> bits <-> audio (binary FSK)."""
import numpy as np

FS = 44100          # sample rate (samples per second)
BIT_DUR = 0.05      # seconds per bit -> 20 bits/sec
F0 = 1200           # tone for bit 0
F1 = 2200           # tone for bit 1
F_PRE = 3000        # preamble tone: "a message is starting"
PRE_DUR = 0.5       # preamble length in seconds
WIN = int(FS * 0.01)  # 10 ms analysis window for finding the preamble


# ---------- sender side ----------
def text_to_bits(text):
    return ''.join(f'{byte:08b}' for byte in text.encode('utf-8'))


def tone(freq, dur):
    t = np.arange(int(FS * dur)) / FS
    return 0.8 * np.sin(2 * np.pi * freq * t)


def modulate(text):
    bits = text_to_bits(text)
    n = int(FS * BIT_DUR)
    # the frequency to play at every single sample
    freq = np.concatenate([np.full(int(FS * PRE_DUR), F_PRE)] +
                          [np.full(n, F1 if b == '1' else F0) for b in bits])
    # glide between frequencies over 5 ms instead of jumping (GFSK-style)
    k = int(FS * 0.005)
    freq = np.convolve(np.pad(freq, k, mode='edge'), np.ones(k) / k, mode='same')[k:-k]
    # phase keeps accumulating, so switching tones never jumps
    phase = 2 * np.pi * np.cumsum(freq) / FS
    signal = 0.8 * np.sin(phase)
    # fade in/out over 5 ms so the start and end don't click
    fade = int(FS * 0.005)
    ramp = np.linspace(0, 1, fade)
    signal[:fade] *= ramp
    signal[-fade:] *= ramp[::-1]
    return np.concatenate([signal, np.zeros(int(FS * 0.2))]).astype(np.float32)


# ---------- receiver side ----------
def energy_at(chunk, freq):
    """How strong is `freq` in this chunk of audio?"""
    spectrum = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
    freqs = np.fft.rfftfreq(len(chunk), 1 / FS)
    return spectrum[np.argmin(np.abs(freqs - freq))]


def find_data_start(signal):
    """Return the sample index where the bits begin (right after the preamble)."""
    floor = 0.05 * WIN / 4           # minimum energy to count as "a tone is playing"
    run = 0
    for i in range(len(signal) // WIN):
        chunk = signal[i * WIN:(i + 1) * WIN]
        e_pre = energy_at(chunk, F_PRE)
        is_pre = e_pre > floor and e_pre > 3 * max(energy_at(chunk, F0), energy_at(chunk, F1))
        if is_pre:
            run += 1
        elif run >= 20:              # saw >= 200 ms of preamble, and it just ended
            return i * WIN
        else:
            run = 0
    return None


def demodulate(signal):
    signal = signal / (np.max(np.abs(signal)) + 1e-9)   # normalise volume
    start = find_data_start(signal)
    if start is None:
        return None, ''
    n = int(FS * BIT_DUR)
    bits = ''
    pos = start
    while pos + n <= len(signal):
        chunk = signal[pos + n // 5: pos + n - n // 5]   # middle 60% of the bit
        e0, e1 = energy_at(chunk, F0), energy_at(chunk, F1)
        if max(e0, e1) < 0.05 * len(chunk) / 4:          # silence -> message over
            break
        bits += '1' if e1 > e0 else '0'
        pos += n
    return bits, bits_to_text(bits)


def bits_to_text(bits):
    usable = len(bits) - len(bits) % 8
    data = bytes(int(bits[i:i + 8], 2) for i in range(0, usable, 8))
    return data.decode('utf-8', errors='replace')