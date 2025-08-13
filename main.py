# main.py
# Jarvis: Voice/Chat assistant with speaker verification (SpeechBrain 1.0+),
# Gemini → OpenRouter fallback, and mode switching.

import os
import time
import threading
import tempfile
import requests
from dotenv import load_dotenv

import pyttsx3
import speech_recognition as sr

import torch
import torchaudio
from speechbrain.inference import SpeakerRecognition

# --------------------------
# Load environment
# --------------------------
load_dotenv()
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")  # lighter & free-tier-friendly

# --------------------------
# Optional: Google Gemini SDK
# (import lazily to avoid hard failure if lib is missing)
# --------------------------
_genai = None
def _ensure_genai():
    global _genai
    if _genai is None:
        import google.generativeai as genai
        _genai = genai
        _genai.configure(api_key=GEMINI_KEY)

# --------------------------
# TTS
# --------------------------
_tts = pyttsx3.init()
def speak(text: str):
    print(f"Jarvis: {text}")
    try:
        _tts.say(text)
        _tts.runAndWait()
    except Exception:
        # fail-safe: don't crash if no TTS backend
        pass

# --------------------------
# Speaker verification (SpeechBrain 1.0+)
# --------------------------
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
verification = SpeakerRecognition.from_hparams(
    source="speechbrain/spkrec-ecapa-voxceleb",
    run_opts={"device": DEVICE}
)

VOICE_SAMPLE_PATH = "voice_sample.wav"  # Your personal reference sample (mono/16k recommended)

def _load_mono_16k(path: str) -> torch.Tensor:
    """Load audio as mono, resample to 16k. Returns tensor shape [1, time]."""
    wav, sr = torchaudio.load(path)  # [channels, time]
    if wav.dim() == 2 and wav.size(0) > 1:
        wav = wav.mean(dim=0, keepdim=True)  # mixdown to mono
    if wav.size(0) == 1:
        pass
    else:
        wav = wav.unsqueeze(0)
    if sr != 16000:
        wav = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)(wav)
    return wav

def is_user_voice(temp_wav_path: str, threshold: float = 0.5) -> bool:
    """Return True if current speaker matches the stored voice sample."""
    if not os.path.exists(VOICE_SAMPLE_PATH):
        # No reference sample → let anyone use voice mode
        return True
    try:
        ref = _load_mono_16k(VOICE_SAMPLE_PATH)
        test = _load_mono_16k(temp_wav_path)
        score, prediction = verification.verify_batch(ref, test)  # score: similarity (higher=more similar)
        s = float(score.item())
        print(f"🔍 Speaker score: {s:.4f} (threshold {threshold}) / predicted_same={bool(prediction)}")
        # Use explicit threshold to control strictness
        return s >= threshold
    except Exception as e:
        print(f"⚠️ Speaker verification error (skipping): {e}")
        return True  # fail open so you can still use Jarvis

# --------------------------
# STT (SpeechRecognition)
# --------------------------
def listen() -> tuple[str, bytes | None]:
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        audio = r.listen(source)
    try:
        text = r.recognize_google(audio)
        return text, audio.get_wav_data()
    except sr.UnknownValueError:
        return "", None
    except sr.RequestError:
        return "", None

# --------------------------
# AI calls
# --------------------------
def call_gemini(prompt: str) -> str:
    if not GEMINI_KEY:
        raise RuntimeError("Gemini key missing.")
    _ensure_genai()
    model = _genai.GenerativeModel(GEMINI_MODEL)
    resp = model.generate_content(prompt)
    return (getattr(resp, "text", None) or "").strip() or "[No response]"

def call_openrouter(prompt: str) -> str:
    if not OPENROUTER_KEY:
        raise RuntimeError("OpenRouter key missing.")
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        # pick any model routed by OpenRouter you like:
        "model": "openai/gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=30)
    if resp.status_code == 200:
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    raise RuntimeError(f"OpenRouter API error: {resp.text}")

def ask_ai(prompt: str) -> str:
    # Try Gemini twice
    for attempt in range(1, 3):
        try:
            return call_gemini(prompt)
        except Exception as e:
            print(f"⚠️ Gemini attempt {attempt} failed: {e}")
    # Fallback to OpenRouter
    try:
        return call_openrouter(prompt)
    except Exception as e:
        return f"❌ All AI services failed: {e}"

# --------------------------
# Mode selection (with 10s timeout to Voice)
# --------------------------
def choose_mode() -> str:
    speak("Choose mode: 1 for Voice, 2 for Chat.")
    mode_box = {"value": None}

    def timer():
        time.sleep(10)
        if mode_box["value"] is None:
            mode_box["value"] = "voice"
            speak("No input detected. Switching to Voice Mode.")

    threading.Thread(target=timer, daemon=True).start()
    try:
        choice = input("Enter 1 for Voice or 2 for Chat: ").strip()
        if choice == "1":
            mode_box["value"] = "voice"
        elif choice == "2":
            mode_box["value"] = "chat"
        else:
            if mode_box["value"] is None:
                speak("Invalid choice. Defaulting to Voice Mode.")
                mode_box["value"] = "voice"
    except Exception:
        if mode_box["value"] is None:
            mode_box["value"] = "voice"
    return mode_box["value"]

# --------------------------
# Helpers
# --------------------------
def save_bytes_to_wav(raw_wav_bytes: bytes) -> str:
    """Save bytes from SpeechRecognition to a temp WAV file and return path."""
    fd, path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    with open(path, "wb") as f:
        f.write(raw_wav_bytes)
    return path

def handle_mode_switch(query_lower: str, current_mode: str) -> str | None:
    if query_lower in ("switch to voice", "voice mode"):
        speak("Switching to Voice Mode.")
        return "voice"
    if query_lower in ("switch to chat", "chat mode"):
        speak("Switching to Chat Mode.")
        return "chat"
    return None

# --------------------------
# Main
# --------------------------
def main():
    mode = choose_mode()
    speak(f"Starting in {mode.capitalize()} Mode.")

    while True:
        if mode == "voice":
            query, wav_bytes = listen()
            if not query:
                speak("I didn't catch that. Please repeat.")
                continue

            # Save the utterance to temp WAV and verify speaker
            if wav_bytes:
                tmp_wav = save_bytes_to_wav(wav_bytes)
                if not is_user_voice(tmp_wav, threshold=0.5):
                    speak("Voice not recognized. Switching to Chat Mode.")
                    mode = "chat"
                    try:
                        os.remove(tmp_wav)
                    except Exception:
                        pass
                    continue
                try:
                    os.remove(tmp_wav)
                except Exception:
                    pass
        else:
            query = input("You: ").strip()
            if not query:
                continue

        # Mode switching commands
        new_mode = handle_mode_switch(query.lower(), mode)
        if new_mode:
            mode = new_mode
            # Immediately continue loop to start listening/reading in new mode
            continue

        # Exit commands
        if query.lower() in ("exit", "quit", "stop"):
            speak("Goodbye!")
            break

        # Ask AI
        reply = ask_ai(query)
        speak(reply)

if __name__ == "__main__":
    main()
