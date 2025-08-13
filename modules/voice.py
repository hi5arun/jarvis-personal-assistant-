import sounddevice as sd
import queue
import vosk
import json
import os

# Path to your Vosk model
MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/vosk-model-small-en-us-0.15")

# Load model
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("Vosk model not found. Download from https://alphacephei.com/vosk/models")

model = vosk.Model(MODEL_PATH)
q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status, flush=True)
    q.put(bytes(indata))

def listen_to_voice():
    """Records and converts speech to text using Vosk offline."""
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                           channels=1, callback=callback):
        print("🎤 Listening... (Press Ctrl+C to stop)")
        rec = vosk.KaldiRecognizer(model, 16000)
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                if result.get("text"):
                    print("🗣 You said:", result["text"])
                    return result["text"]

def speak_text(text):
    """Speaks out text (Windows built-in TTS)."""
    import pyttsx3
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
