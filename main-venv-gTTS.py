
from gtts import gTTS
import PyPDF2
from pathlib import Path
import tempfile
import re
import subprocess

# Налаштування
PDF_PATH = Path(
    "books/Чарівна-Таємниця-жіночої-душі-Джон-ЕлдреджСтейсі-Елдредж.pdf"
)

LANGUAGE = "uk"
SLOW = False
SPEED = 2.8  # 1.0 = звичайна, 1.2 = на 20% швидше

# Назви файлів
mp3_path = PDF_PATH.with_suffix(".mp3")
temp_mp3_path = PDF_PATH.with_name(PDF_PATH.stem + "_temp.mp3")


def split_text(text, max_length=4000):
    sentences = re.split(r'(?<=[.!?])\s+', text)

    chunks = []
    current = ""

    for sentence in sentences:
        while len(sentence) > max_length:
            if current:
                chunks.append(current)
                current = ""

            chunks.append(sentence[:max_length])
            sentence = sentence[max_length:]

        if len(current) + len(sentence) + 1 > max_length:
            if current:
                chunks.append(current)
            current = sentence
        else:
            current += " " + sentence if current else sentence

    if current:
        chunks.append(current)

    return chunks


# Читання PDF
print("Читання PDF...")

with open(PDF_PATH, "rb") as file:
    reader = PyPDF2.PdfReader(file)
    text = " ".join(
        page.extract_text() or "" for page in reader.pages
    )

if not text.strip():
    raise ValueError("PDF не містить тексту!")

print(f"Прочитано символів: {len(text)}")

# Розбиття тексту
chunks = split_text(text)
print(f"Кількість частин: {len(chunks)}")

# Генерація MP3
print("Генерація аудіо...")

with tempfile.TemporaryDirectory() as temp_dir:
    with open(temp_mp3_path, "wb") as output:

        for i, chunk in enumerate(chunks):
            print(f"Обробка частини {i + 1}/{len(chunks)}")

            tts = gTTS(
                text=chunk,
                lang=LANGUAGE,
                slow=SLOW
            )

            temp_path = Path(temp_dir) / f"part_{i}.mp3"
            tts.save(str(temp_path))

            with open(temp_path, "rb") as part:
                output.write(part.read())
            sleep(5)

# Зміна швидкості через FFmpeg
if SPEED != 1.0:
    print(f"Зміна швидкості: {SPEED}x")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i", str(temp_mp3_path),
            "-filter:a", f"atempo={SPEED}",
            "-b:a", "192k",
            str(mp3_path)
        ],
        check=True
    )

    temp_mp3_path.unlink()

else:
    temp_mp3_path.rename(mp3_path)

print(f"Аудіокнигу збережено: {mp3_path}")

