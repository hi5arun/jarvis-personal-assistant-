import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import tempfile
import os
from google.cloud import speech
from gtts import gTTS
import playsound

# Google Cloud Speech-to-Text setup
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "path_to_your_service_account.json"
speech_client = speech.SpeechClient()

def listen_to_voice(duration=5, fs=16000):
    """Records voice from mic and returns transcribed text."""
    print("🎤 Listening...")
    audio_data = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype=np.int16)
    sd.wait()

    # Save audio temporarily
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmpfile:
        wav.write(tmpfile.name, fs, audio_data)
        tmpfile_path = tmpfile.name

    with open(tmpfile_path, "rb") as audio_file:
        content = audio_file.read()

    audio = speech.RecognitionAudio(content=content)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=fs,
        language_code="en-US"
    )

    response = speech_client.recognize(config=config, audio=audio)
    os.remove(tmpfile_path)

    if response.results:
        transcript = response.results[0].alternatives[0].transcript
        print(f"🗣 You said: {transcript}")
        return transcript
    else:
        print("❌ No speech detected.")
        return ""

def speak_text(text):
    """Converts text to speech and plays it."""
    if not text.strip():
        return
    tts = gTTS(text=text, lang="en")
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmpfile:
        temp_path = tmpfile.name
        tts.save(temp_path)
    playsound.playsound(temp_path)
    os.remove(temp_path)
