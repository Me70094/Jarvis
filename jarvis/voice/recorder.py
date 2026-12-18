import sounddevice as sd
import soundfile as sf
import lameenc
import os

duration = 5
sample_rate = 44100

recording = sd.rec(
    int(duration * sample_rate),
    samplerate=sample_rate,
    channels=1
)

sd.wait()


sf.write("temp.wav", recording, sample_rate)

audio, sr = sf.read("temp.wav", dtype="int16")

encoder = lameenc.Encoder()
encoder.set_bit_rate(192)
encoder.set_in_sample_rate(sr)
encoder.set_channels(1)
encoder.set_quality(2)

mp3_data = encoder.encode(audio.tobytes())
mp3_data += encoder.flush()

with open("audio.mp3", "wb") as f:
    f.write(mp3_data)

os.remove("temp.wav")

print("saved")