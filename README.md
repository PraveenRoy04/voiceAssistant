# Partner: Python Voice Assistant

A small voice assistant you talk to with a wake word. Say **"partner"** followed by a command and it plays songs on YouTube, tells the time, reads Wikipedia summaries and tells jokes, answering out loud.

## Features

| Say | What happens |
|---|---|
| `partner play <song>` | Opens the song on YouTube |
| `partner time` | Speaks the current time |
| `partner search <topic>` | Reads a 2-sentence Wikipedia summary |
| `partner joke` | Tells a programming joke |
| `partner what can you do` | Lists what it can do |
| `partner exit` | Stops the assistant |

- **Text mode** (`--text`): type commands instead of speaking, handy without a microphone.
- Handles unclear speech, Wikipedia pages with several meanings, and network errors without crashing.
- Command logic is separated from the microphone and speaker, so it is unit-tested.

## Tech stack

Python 3.9+ · SpeechRecognition (Google Web Speech API) · PyAudio · pyttsx3 (offline text-to-speech) · pywhatkit · wikipedia · pyjokes · pytest

## Quick start

```bash
git clone https://github.com/PraveenRoy04/voiceAssistant.git
cd voiceAssistant
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python voice_assistant.py          # speak to it
python voice_assistant.py --text   # type to it
```

On Linux, PyAudio needs PortAudio first: `sudo apt install portaudio19-dev`. On macOS: `brew install portaudio`.

Speech recognition, YouTube and Wikipedia need an internet connection. Text-to-speech works offline.

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```

## How it works

```
microphone ─► SpeechRecognition ─► strip_wake_word() ─► handle_command() ─► pyttsx3 speaks the reply
                                                             │
                                           YouTube / Wikipedia / jokes
```

`handle_command()` only decides the reply. The functions that touch the network are passed in, which keeps it easy to test and to extend.

## Customise

- **Wake word:** change `WAKE_WORD` at the top of `voice_assistant.py`.
- **New command:** add an `if` branch in `handle_command()` and a test in `tests/test_commands.py`.

## Project structure

```
voice_assistant.py    # assistant: command logic + microphone/speaker loop
tests/                # unit tests for the command logic
requirements.txt      # runtime dependencies
requirements-dev.txt  # + pytest
```

## License

[PolyForm Noncommercial 1.0.0](LICENSE). Free to use, study and modify for learning and other non-commercial purposes. Commercial use is not allowed without permission.

Made by [Praveen Roy](https://github.com/PraveenRoy04).
