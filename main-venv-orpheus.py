from scipy.io.wavfile import write
from orpheus_cpp import OrpheusCpp
import numpy as np

for lang, model in OrpheusCpp.lang_to_model.items():
    print(f"{lang}: {model}")
orpheus = OrpheusCpp(verbose=False, lang="en")

text = "Привіт! Тестуємо український текст. Як твої справи?"

chunks = []

for sr, chunk in orpheus.stream_tts_sync(
    text,
    options={"voice_id": "tara"}
):
    chunks.append(chunk)

audio = np.concatenate(chunks, axis=1)

write("output.wav", 24000, np.concatenate(audio))
