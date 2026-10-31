from gtts import gTTS

texts = [
    "Hello, this is an urgent message. Please transfer the money today.",
    "I have had an accident and I need help. Send the payment right now.",
    "Good morning, this is your bank. Please confirm your account details.",
]
for i, t in enumerate(texts, 1):
    gTTS(t, lang="en").save(f"sample_audio/fake{i}.mp3")
print("done")