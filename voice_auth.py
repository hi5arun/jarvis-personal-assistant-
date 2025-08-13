import numpy as np
import sounddevice as sd
import torch
from speechbrain.inference import EncoderClassifier
from scipy.spatial.distance import cosine

DURATION = 3  # seconds
PROFILE_FILE = "voice_profile.npy"
THRESHOLD = 0.25  # Lower is stricter

def verify_voice():
    print("🎤 Please speak for authentication...")
    audio = sd.rec(int(DURATION * 16000), samplerate=16000, channels=1, dtype='float32')
    sd.wait()

    audio_tensor = torch.tensor(audio[:, 0]).unsqueeze(0)
    classifier = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb")
    embedding = classifier.encode_batch(audio_tensor).squeeze().detach().cpu().numpy()

    saved_embedding = np.load(PROFILE_FILE)
    similarity = 1 - cosine(saved_embedding, embedding)

    print(f"🔍 Voice similarity: {similarity:.2f}")
    return similarity > (1 - THRESHOLD)
