

## Develop on local computer

#### Python creation of requirements.txt:
```bash
python3.10 -m venv ./venv-orpheus
source venv-orpheus/bin/activate
pip3.10 install orpheus-cpp
pip3.10 install scipy numpy
pip3.10 install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
pip3.10 freeze > requirements-venv-orpheus.txt
deactivate
```

#### Python installation of requirements.txt:
```bash
python3.10 -m venv ./venv-orpheus
source venv-orpheus/bin/activate
python --version # Python 3.10.12
pip3.10 install -r requirements-venv-orpheus.txt
```

#### How to run in terminal:
```bash
source venv-orpheus/bin/activate
python3.10 main-venv-orpheus.py
ls  ~/.cache/huggingface/hub/ # show downloaded model
deactivate
```




