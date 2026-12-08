"""receiver.py - listen on the microphone forever and print any messages it hears."""
import queue
import numpy as np
import sounddevice as sd
import modem

CHUNK = int(modem.FS * 0.1)    # the mic hands us audio 100 ms at a time
TAIL = int(modem.FS * 0.15)    # this much silence after the data = message is over


class Receiver:
    """Collects audio chunk by chunk and returns the text once a whole message has arrived."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.buf = np.zeros(0, dtype=np.float32)
        self.start = None          # where the data begins, once the preamble has been heard

    def feed(self, chunk):
        self.buf = np.concatenate([self.buf, chunk])
        sig = self.buf / (np.max(np.abs(self.buf)) + 1e-9)   # normalise volume

        # Phase 1: waiting for a preamble
        if self.start is None:
            self.start = modem.find_data_start(sig)
            if self.start is None:
                # nothing yet: keep only the last second so the buffer doesn't grow forever
                self.buf = self.buf[-modem.FS:]
                return None
            print("  [preamble detected, receiving...]")

        # Phase 2: receiving data, finished once the end of the buffer is silent
        if len(sig) - self.start < TAIL:
            return None
        tail = sig[-TAIL:]
        loudest = max(modem.energy_at(tail, modem.F0), modem.energy_at(tail, modem.F1))
        if loudest > 0.05 * TAIL / 4:
            return None                # still hearing data tones
        bits, text = modem.demodulate(self.buf)
        self.reset()
        return text


def main():
    q = queue.Queue()

    def on_audio(indata, frames, time, status):   # called by sounddevice in the background
        q.put(indata[:, 0].copy())

    rx = Receiver()
    with sd.InputStream(samplerate=modem.FS, channels=1, blocksize=CHUNK, callback=on_audio):
        print("Listening on the microphone... (press the red Stop button to quit)")
        while True:
            text = rx.feed(q.get())
            if text is not None:
                print("Received:", text)


if __name__ == "__main__":
    main()