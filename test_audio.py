# Create test_audio.py
import numpy as np
from scipy.io.wavfile import write

# Create a simple tone
sample_rate = 16000
duration = 3.0
frequency = 440.0

t = np.linspace(0, duration, int(sample_rate * duration))
audio = 0.5 * np.sin(2 * np.pi * frequency * t)
audio_int16 = (audio * 32767).astype(np.int16)

write("test_audio.wav", sample_rate, audio_int16)
print("Created test_audio.wav")