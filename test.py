import torch
import torchaudio
from speechbrain.inference import SpeakerRecognition

# Load the speaker recognition model
verification = SpeakerRecognition.from_hparams(
    source="speechbrain/spkrec-ecapa-voxceleb",
    run_opts={"device": "cuda" if torch.cuda.is_available() else "cpu"}
)

# Load your reference audio (replace with your file path)
signal, sr = torchaudio.load("ref.wav")
if sr != 16000:
    transform = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
    signal = transform(signal)

# Load another audio to compare
signal2, sr2 = torchaudio.load("test.wav")
if sr2 != 16000:
    transform = torchaudio.transforms.Resample(orig_freq=sr2, new_freq=16000)
    signal2 = transform(signal2)

# Run speaker verification
score, prediction = verification.verify_batch(signal, signal2)

print(f"Score: {score.item():.4f}")
print(f"Same speaker: {prediction}")
