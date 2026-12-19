
import argparse
import wave
import pymupdf

from pathlib import Path
from piper_tts import PiperVoice, SynthesisConfig


def read_input(input_path: Path):
    """Читає PDF або TXT та повертає текстові фрагменти."""

    extension = input_path.suffix.lower()

    if extension == ".pdf":
        print("Відкриття PDF...")

        pdf = pymupdf.open(input_path)

        try:
            total_pages = len(pdf)

            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()

                if not text:
                    print(
                        f"Сторінка {page_number}/{total_pages}: "
                        "немає тексту, пропускаю."
                    )
                    continue

                print(
                    f"Сторінка {page_number}/{total_pages}: "
                    "генерація аудіо..."
                )

                yield text

                print(f"Сторінка {page_number} завершена.")

        finally:
            pdf.close()

    elif extension == ".txt":
        print("Відкриття TXT...")

        text = input_path.read_text(encoding="utf-8-sig").strip()

        if not text:
            raise ValueError("TXT-файл порожній.")

        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n")
            if paragraph.strip()
        ]

        total_paragraphs = len(paragraphs)

        for paragraph_number, paragraph in enumerate(
            paragraphs, start=1
        ):
            print(
                f"Абзац {paragraph_number}/{total_paragraphs}: "
                "генерація аудіо..."
            )

            yield paragraph

            print(f"Абзац {paragraph_number} завершено.")

    else:
        raise ValueError(
            f"Непідтримуваний формат: {extension}. "
            "Дозволені формати: PDF, TXT."
        )


def input_to_audio(
    input_path: str,
    model_path: str,
    output_path: str,
    sentence_silence: float = 0.3,
    speed: float = 1.0,
    volume: float = 1.0,
    use_cuda: bool = False,
):
    input_path = Path(input_path)
    model_path = Path(model_path)
    output_path = Path(output_path)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Файл не знайдено: {input_path}"
        )

    if not model_path.exists():
        raise FileNotFoundError(
            f"Модель не знайдена: {model_path}"
        )

    if speed <= 0:
        raise ValueError(
            "Швидкість повинна бути більшою за 0."
        )

    if not 0 <= volume <= 1:
        raise ValueError(
            "Гучність повинна бути від 0 до 1."
        )

    if sentence_silence < 0:
        raise ValueError(
            "Пауза не може бути від'ємною."
        )

    print("Завантаження моделі Piper...")

    voice = PiperVoice.load(
        str(model_path),
        use_cuda=use_cuda
    )

    syn_config = SynthesisConfig(
        length_scale=1.0 / speed,
        volume=volume,
        noise_scale=0.667,
        noise_w_scale=0.8,
        normalize_audio=True,
    )

    total_chunks = 0
    audio_started = False

    print(f"Обробка файлу: {input_path}")

    with wave.open(str(output_path), "wb") as wav_file:

        for text in read_input(input_path):

            for chunk in voice.synthesize(
                text,
                syn_config=syn_config
            ):

                if not audio_started:
                    wav_file.setframerate(chunk.sample_rate)
                    wav_file.setsampwidth(chunk.sample_width)
                    wav_file.setnchannels(chunk.sample_channels)

                    audio_started = True

                else:
                    silence_size = int(
                        chunk.sample_rate
                        * sentence_silence
                        * chunk.sample_width
                        * chunk.sample_channels
                    )

                    wav_file.writeframes(
                        b"\x00" * silence_size
                    )

                wav_file.writeframes(
                    chunk.audio_int16_bytes
                )

                total_chunks += 1

    if not audio_started:
        output_path.unlink(missing_ok=True)

        raise ValueError(
            "Не вдалося згенерувати аудіо. "
            "Перевірте вміст вхідного файлу."
        )

    print("\nГенерацію завершено!")
    print(f"Файл: {output_path}")
    print(f"Аудіофрагментів: {total_chunks}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Конвертація PDF/TXT у WAV за допомогою Piper TTS"
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Шлях до вхідного PDF або TXT"
    )

    parser.add_argument(
        "--model",
        required=True,
        help="Шлях до моделі Piper ONNX"
    )

    parser.add_argument(
        "-o", "--output",
        default="output.wav",
        help="Назва вихідного WAV-файлу"
    )

    parser.add_argument(
        "--silence",
        type=float,
        default=0.3,
        help="Пауза між аудіофрагментами в секундах"
    )

    parser.add_argument(
        "--speed",
        type=float,
        default=1.0,
        help="Швидкість мовлення (1.0 = стандартна, більше = швидше)"
    )

    parser.add_argument(
        "--volume",
        type=float,
        default=1.0,
        help="Гучність (від 0.0 до 1.0)"
    )

    parser.add_argument(
        "--cuda",
        action="store_true",
        help="Використовувати CUDA"
    )

    args = parser.parse_args()

    input_to_audio(
        input_path=args.input,
        model_path=args.model,
        output_path=args.output,
        sentence_silence=args.silence,
        speed=args.speed,
        volume=args.volume,
        use_cuda=args.cuda,
    )

