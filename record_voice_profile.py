# record_voice_sample.py
import time
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav

DURATION = 5  # seconds
FS = 16000    # 16 kHz mono recommended

print("🎤 Recording your voice sample for 5 seconds... Speak naturally.")
audio = sd.rec(int(DURATION * FS), samplerate=FS, channels=1, dtype="float32")
sd.wait()
audio_int16 = np.int16(audio * 32767)
wav.write("voice_sample.wav", FS, audio_int16)
print("✅ Saved voice_sample.wav (16kHz mono).")
