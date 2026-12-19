

## Develop on local computer

#### Python creation of requirements.txt:
```bash
python3.10 -m venv ./venv-piper
source venv-piper/bin/activate
pip3.10 install piper-tts
pip3.10 install pymupdf
pip3.10 freeze > requirements-venv-piper.txt
deactivate
```

#### Python installation of requirements.txt:
```bash
python3.10 -m venv ./venv-piper
source venv-piper/bin/activate
python --version # Python 3.10.12
pip3.10 install -r requirements-venv-piper.txt
```

#### How to run in terminal:
```bash
source venv-piper/bin/activate

python3 -m piper_tts.download_voices # List voices with
python3 -m piper_tts.download_voices uk_UA-tetiana-high --data-dir ./piper-onnx # download

python3 main-venv-piper.py \
    --input ./books/Чарівна-Таємниця-жіночої-душі-Джон-ЕлдреджСтейсі-Елдредж.pdf \
    --model ./piper-onnx/uk_UA-tetiana-high.onnx \
    --speed 2.8 \
    --volume 0.7 \
    --silence 0.3 \
    --output ./books/Чарівна-Таємниця-жіночої-душі-Джон-ЕлдреджСтейсі-Елдредж.wav

deactivate
```


#### How to run in terminal CLI:
```bash
source venv-piper/bin/activate

python3 -m piper_tts.download_voices # List voices with
python3 -m piper_tts.download_voices uk_UA-tetiana-high --data-dir ./piper-onnx # download
python3 -m piper_tts -m uk_UA-tetiana-high -f piper-test.wav --data-dir ./piper-onnx -- 'Привіт. Тестовий текст.'
python3 -m piper_tts -m uk_UA-tetiana-high -f piper-test.wav --data-dir ./piper-onnx --volume 1.5 --input-file ./requirements-venv-piper.txt

deactivate
```


