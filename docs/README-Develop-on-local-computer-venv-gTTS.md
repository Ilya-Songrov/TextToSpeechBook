

## Develop on local computer

#### Python creation of requirements.txt:
```bash
python3.10 -m venv ./venv-gTTS
source venv-gTTS/bin/activate
pip3.10 install gTTS==2.5.4
pip3.10 install PyPDF2==3.0.1
pip3.10 freeze > requirements-venv-gTTS.txt
deactivate
```

#### Python installation of requirements.txt:
```bash
python3.10 -m venv ./venv-gTTS
source venv-gTTS/bin/activate
python --version # Python 3.10.12
pip3.10 install -r requirements-venv-gTTS.txt
```

#### How to run in terminal:
```bash
source venv-gTTS/bin/activate
python3.10 main-venv-gTTS.py
deactivate
```

