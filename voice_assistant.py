"""Partner: a small voice assistant.

Say "partner" followed by a command, e.g. "partner play lo-fi beats".
Run with --text to type commands instead of speaking (no microphone needed).
"""

from __future__ import annotations

import argparse
import datetime as dt
from typing import Callable

WAKE_WORD = "partner"
EXIT_WORDS = ("exit", "quit", "stop", "goodbye")

HELP_TEXT = (
    "I can play a song on YouTube, tell the time, search Wikipedia "
    "and tell jokes. Say 'partner' followed by a command."
)


def strip_wake_word(heard: str, wake_word: str = WAKE_WORD) -> str | None:
    """Return the command after the wake word, or None if it wasn't said."""
    heard = heard.lower().strip()
    if wake_word not in heard:
        return None
    return heard.split(wake_word, 1)[1].strip()


def handle_command(
    command: str,
    *,
    play: Callable[[str], None] | None = None,
    search: Callable[[str], str] | None = None,
    joke: Callable[[], str] | None = None,
    now: Callable[[], dt.datetime] = dt.datetime.now,
) -> str:
    """Turn a command into the reply to speak.

    Side effects (YouTube, Wikipedia, jokes) are passed in so the logic can be
    tested without a network or microphone.
    """
    command = command.lower().strip()

    if command.startswith("play "):
        song = command.removeprefix("play ").strip()
        if play:
            play(song)
        return f"Playing {song}"
    if "time" in command:
        return "Current time is " + now().strftime("%I:%M %p")
    if command.startswith("search "):
        topic = command.removeprefix("search ").strip()
        return search(topic) if search else f"Searching for {topic}"
    if "joke" in command:
        return joke() if joke else "I have no jokes loaded."
    if "who is your creator" in command or "who made you" in command:
        return "I was created by Praveen Roy."
    if "what can you do" in command or command == "help":
        return HELP_TEXT
    if "who are you" in command:
        return "I am Partner, your virtual assistant."
    return "Sorry, I didn't catch that. Please say the command again."


# ---------------------------------------------------------------- real I/O ---

def wikipedia_summary(topic: str) -> str:
    import wikipedia

    try:
        return wikipedia.summary(topic, sentences=2)
    except wikipedia.exceptions.DisambiguationError as err:
        return f"'{topic}' can mean several things, for example {', '.join(err.options[:3])}."
    except wikipedia.exceptions.PageError:
        return f"I couldn't find a Wikipedia page for {topic}."
    except Exception:  # network errors and the like
        return "I couldn't reach Wikipedia right now."


def play_on_youtube(song: str) -> None:
    import pywhatkit

    pywhatkit.playonyt(song)


def random_joke() -> str:
    import pyjokes

    return pyjokes.get_joke()


class Speaker:
    """Text-to-speech, falling back to printing if no TTS engine is available."""

    def __init__(self, voice_index: int = 1) -> None:
        try:
            import pyttsx3

            self.engine = pyttsx3.init()
            voices = self.engine.getProperty("voices")
            if voices:
                self.engine.setProperty("voice", voices[min(voice_index, len(voices) - 1)].id)
        except Exception:
            self.engine = None

    def say(self, text: str) -> None:
        print(f"Partner: {text}")
        if self.engine:
            self.engine.say(text)
            self.engine.runAndWait()


def listen(recognizer, microphone) -> str:
    """Record one phrase and return it as text ('' if nothing was understood)."""
    import speech_recognition as sr

    with microphone as source:
        print("Listening...")
        audio = recognizer.listen(source, phrase_time_limit=6)
    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        print("Speech service unavailable. Check your internet connection.")
        return ""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", action="store_true", help="type commands instead of speaking")
    parser.add_argument("--no-voice", action="store_true", help="print replies instead of speaking them")
    args = parser.parse_args()

    speaker = Speaker()
    if args.no_voice:
        speaker.engine = None

    if args.text:
        get_input = lambda: input(f"You (start with '{WAKE_WORD}'): ")  # noqa: E731
    else:
        import speech_recognition as sr

        recognizer, microphone = sr.Recognizer(), sr.Microphone()
        get_input = lambda: listen(recognizer, microphone)  # noqa: E731

    speaker.say(f"Hi! Say '{WAKE_WORD}' followed by a command. Say '{WAKE_WORD} exit' to stop.")
    while True:
        try:
            heard = get_input()
        except (KeyboardInterrupt, EOFError):
            break
        command = strip_wake_word(heard)
        if command is None:
            continue
        if command in EXIT_WORDS:
            break
        speaker.say(
            handle_command(command, play=play_on_youtube, search=wikipedia_summary, joke=random_joke)
        )
    speaker.say("Goodbye!")


if __name__ == "__main__":
    main()
