# Transmitting Data over Sound: An FSK Audio Modem

Send text from one program to another as sound. `sender.py` turns typed text into
tones and plays them through the speaker; `receiver.py` listens on the microphone
and turns the tones back into text.

- Modulation: binary FSK, 1200 Hz = bit 0, 2200 Hz = bit 1
- Speed: 50 ms per bit (20 bits/s), 8 bits per character (UTF-8)
- Sync: a 0.5 s, 3000 Hz preamble marks the start of every message
- Smoothing: 5 ms frequency glide (GFSK-style) and 5 ms fade in/out

## Requirements

- Windows, macOS or Linux with a speaker and a microphone
- Python 3.12 (tested with 3.12.7)
- The packages in `requirements.txt`: numpy, librosa, sounddevice, scipy, matplotlib

## Setup

### 1. Get the code

```powershell
git clone <repository URL>
cd NetworkApp
```

### 2. Create a virtual environment

A virtual environment keeps this project's packages separate from the rest of your computer.

**Command line (Windows PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

On macOS or Linux, use `source .venv/bin/activate` instead.
After activating, your prompt starts with `(.venv)`.

If PowerShell refuses to run `Activate.ps1`, allow local scripts once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**PyCharm:** click the Python interpreter in the bottom-right corner, then
**Add New Interpreter → Add Local Interpreter → Virtualenv Environment → Generate new**,
with the location set to the project's `.venv` folder and Python 3.12 as the base interpreter.

### 3. Install the packages with pip

Run this in a terminal where the virtual environment is active
(in PyCharm: the **Terminal** tool window, Alt+F12 — not the Python Console):

```powershell
pip install -r requirements.txt
```

Or install them by name:

```powershell
pip install numpy librosa sounddevice scipy matplotlib
```

Check that it worked:

```powershell
python -c "import numpy, librosa, sounddevice; print('all good')"
```

## Running it

1. Start the receiver first:

   ```powershell
   python receiver.py
   ```

   Wait for `Listening on the microphone...`.

2. In a second terminal (or a second PyCharm Run tab), start the sender:

   ```powershell
   python sender.py
   ```

3. Type a message at the `Send>` prompt and press Enter. The tones play through the
   speaker, and the receiver prints `Received: <your message>`.

The microphone has to hear the speaker: use speakers (not headphones you are wearing),
or hold the headphones right over the microphone. Sender and receiver can run on the
same computer or on two different computers.

## Testing without a microphone

```powershell
python test_loopback.py      # encode -> WAV file with noise -> decode, prints "Match!"
python plot_spectrogram.py   # shows the spectrogram of message.wav
```

## Files

| File | Role |
| --- | --- |
| `modem.py` | Physical layer: modulation, preamble detection, demodulation |
| `sender.py` | Reads typed messages and plays them through the speaker |
| `receiver.py` | Listens on the microphone and prints received messages |
| `test_loopback.py` | Tests the modem through a WAV file with added noise |
| `plot_spectrogram.py` | Draws the spectrogram of `message.wav` |
| `requirements.txt` | Package versions used |

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Cannot run program ...\.venv\Scripts\python.exe` | The virtual environment is missing or was moved. Delete `.venv`, create it again (step 2) and reinstall (step 3). |
| Renamed or moved the project folder and nothing runs | A virtual environment stores its own path, so it breaks when moved. Recreate it as above. |
| PyCharm runs a different file | The run configuration at the top points at another script. Right-click the file and choose **Run**. |
| Receiver prints `Received:` with nothing after it | The preamble was heard but the data was not. Turn the volume up, move the speaker closer, and turn off Windows microphone **Audio enhancements** / noise suppression. |
| Receiver prints nothing | Check that Windows is using the right microphone (Settings → System → Sound → Input). |
