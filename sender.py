"""sender.py - type a message, it gets played out of the speaker as FSK tones."""
import sounddevice as sd
import modem

print("Type a message and press Enter to send it (empty line to quit).")
while True:
    text = input("Send> ")
    if not text:
        break
    audio = modem.modulate(text)
    print(f"  playing {len(text) * 8} bits ({len(audio) / modem.FS:.1f} s)...")
    sd.play(audio, modem.FS)
    sd.wait()                      # block until the sound has finished playing
    print("  sent.")