import whisper

audio = "audio.mp3"

model = whisper.load_model("base")
result = model.transcribe(audio)

print(result["text"])

with open("transcript.txt", "w", encoding="utf-8") as f:
    f.write(result["text"])