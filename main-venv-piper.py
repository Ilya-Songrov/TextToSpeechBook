
import argparse
import wave
import pymupdf

from pathlib import Path
from piper_tts import PiperVoice, SynthesisConfig


def pdf_to_audio(
    pdf_path: str,
    model_path: str,
    output_path: str,
    sentence_silence: float = 0.3,
    speed: float = 1.0,
    volume: float = 1.0,
    use_cuda: bool = False,
):
    pdf_path = Path(pdf_path)
    model_path = Path(model_path)
    output_path = Path(output_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF не знайдено: {pdf_path}")

    if not model_path.exists():
        raise FileNotFoundError(f"Модель не знайдена: {model_path}")

    if speed <= 0:
        raise ValueError("Швидкість повинна бути більшою за 0.")

    if not 0 <= volume <= 1:
        raise ValueError("Гучність повинна бути від 0 до 1.")

    print("Завантаження моделі Piper...")

    voice = PiperVoice.load(
        str(model_path),
        use_cuda=use_cuda
    )

    # Налаштування синтезу
    syn_config = SynthesisConfig(
        length_scale=1.0 / speed,
        volume=volume,
        noise_scale=0.667,
        noise_w_scale=0.8,
        normalize_audio=True,
    )

    print("Відкриття PDF...")
    pdf = pymupdf.open(pdf_path)

    total_pages = len(pdf)
    total_sentences = 0
    audio_started = False

    with wave.open(str(output_path), "wb") as wav_file:

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text("text").strip()

            if not text:
                print(f"Сторінка {page_number}: немає тексту, пропускаю.")
                continue

            print(
                f"Сторінка {page_number}/{total_pages}: "
                f"генерація аудіо..."
            )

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

                wav_file.writeframes(chunk.audio_int16_bytes)
                total_sentences += 1

            print(f"Сторінка {page_number} завершена.")

    pdf.close()

    if not audio_started:
        output_path.unlink(missing_ok=True)
        raise ValueError(
            "Не вдалося отримати текст із PDF. "
            "Можливо, документ складається зі сканів."
        )

    print("\nГенерацію завершено!")
    print(f"Файл: {output_path}")
    print(f"Оброблено сторінок: {total_pages}")
    print(f"Аудіофрагментів: {total_sentences}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Конвертація PDF у WAV за допомогою Piper TTS"
    )

    parser.add_argument(
        "--pdf",
        required=True,
        help="Шлях до PDF-файлу"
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
        help="Пауза між фрагментами в секундах"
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

    pdf_to_audio(
        pdf_path=args.pdf,
        model_path=args.model,
        output_path=args.output,
        sentence_silence=args.silence,
        speed=args.speed,
        volume=args.volume,
        use_cuda=args.cuda,
    )

