
import math
import wave
import struct
import subprocess
import tempfile
import os
import re
import time
import random
import shutil
import platform


# =====================================
# N14C MUSICODE ENGINE
# =====================================

SAMPLE_RATE = 44100
VOLUME = 0.3
DURATION = 0.4
BPM = 120

CURRENT_INSTRUMENT = "piano"

INSTRUMENTS = {
    "piano": 0,
    "violin": 40,
    "cello": 42,
    "flute": 73,
    "drums": 0
}

NOTES = {
    "c": 0, "d": 2, "e": 4,
    "f": 5, "g": 7, "a": 9, "b": 11
}

SOLFEGE = {
    "do": "c",
    "re": "d",
    "mi": "e",
    "fa": "f",
    "sol": "g",
    "la": "a",
    "si": "b",
    "ti": "b"
}

do = "do"
RE_NOTE = "re"
mi = "mi"
fa = "fa"
sol = "sol"
la = "la"
si = "si"
ti = "ti"


# =====================================
# NOTE CONVERSION
# =====================================

def frequency(name):
    name = name.strip().lower()

    for syllable in sorted(SOLFEGE, key=len, reverse=True):
        if name.startswith(syllable):
            name = SOLFEGE[syllable] + name[len(syllable):]
            break

    if name.endswith("/"):
        name = name[:-1] + "b"

    match = re.fullmatch(
        r"([a-g])([#b]?)(?:/(\d+))?",
        name
    )

    if not match:
        raise ValueError(f"Unknown note: {name}")

    letter, accidental, octave_text = match.groups()

    semitone = NOTES[letter]

    if accidental == "#":
        semitone += 1
    elif accidental == "b":
        semitone -= 1

    octave = int(octave_text) if octave_text else 4

    midi = 12 * (octave + 1) + semitone

    return 440 * (2 ** ((midi - 69) / 12))


def midi_number(name):
    freq = frequency(name)
    return round(69 + 12 * math.log2(freq / 440))


# =====================================
# GLOBAL CONTROLS
# =====================================

def tempo(bpm):
    global BPM

    if bpm <= 0:
        raise ValueError("Tempo must be greater than zero.")

    BPM = bpm
    print(f"Tempo: {BPM} BPM")


def instrument(name):
    global CURRENT_INSTRUMENT

    name = name.lower()

    if name not in INSTRUMENTS:
        raise ValueError(
            f"Unknown instrument: {name}. "
            f"Available: {', '.join(INSTRUMENTS)}"
        )

    CURRENT_INSTRUMENT = name
    print(f"Instrument: {name}")


# =====================================
# SOUND SYNTHESIS
# =====================================

def make_sound(freq, duration, instrument_name):
    count = max(1, int(SAMPLE_RATE * duration))
    output = []

    for i in range(count):
        t = i / SAMPLE_RATE
        progress = t / max(duration, 0.001)

        if instrument_name == "piano":
            envelope = math.exp(-5 * progress)

            sound = (
                math.sin(2 * math.pi * freq * t)
                + 0.35 * math.sin(2 * math.pi * freq * 2 * t)
                + 0.15 * math.sin(2 * math.pi * freq * 3 * t)
            )

            sound *= envelope

        elif instrument_name == "violin":
            attack = min(1, progress * 12)
            envelope = attack * (
                0.85 + 0.15 * math.exp(-progress)
            )

            sound = sum(
                math.sin(2 * math.pi * freq * h * t) / h
                for h in range(1, 7)
            ) / 1.8

            sound *= envelope

        elif instrument_name == "cello":
            attack = min(1, progress * 7)
            envelope = attack * math.exp(-0.7 * progress)

            sound = (
                math.sin(2 * math.pi * freq * t)
                + 0.3 * math.sin(2 * math.pi * freq * 2 * t)
                + 0.2 * math.sin(2 * math.pi * freq * 3 * t)
            )

            sound *= envelope

        elif instrument_name == "flute":
            envelope = min(1, progress * 15)
            envelope *= min(1, (1 - progress) * 15)

            sound = (
                math.sin(2 * math.pi * freq * t)
                + 0.12 * math.sin(2 * math.pi * freq * 2 * t)
            )

            sound *= envelope

        elif instrument_name == "drums":
            envelope = math.exp(-12 * progress)
            noise = random.uniform(-1, 1)

            kick = math.sin(
                2 * math.pi * freq * math.exp(-8 * progress) * t
            )

            sound = (noise * 0.45 + kick * 0.8) * envelope

        else:
            raise ValueError("Unsupported instrument.")

        output.append(sound)

    return output


# =====================================
# WAV RENDERING
# =====================================

def render(events, total_beats):
    total_seconds = total_beats * 60 / BPM
    total_samples = max(1, int(SAMPLE_RATE * total_seconds))

    audio = [0.0] * total_samples

    for notes, start, beats, inst in events:
        start_sample = int(start * 60 / BPM * SAMPLE_RATE)
        duration = beats * 60 / BPM

        for note in notes:
            freq = frequency(note)
            sound = make_sound(freq, duration, inst)

            for i, sample in enumerate(sound):
                position = start_sample + i

                if position < total_samples:
                    audio[position] += (
                        sample * VOLUME / max(1, len(notes))
                    )

    samples = []

    for value in audio:
        value = max(-1, min(1, value))
        samples.append(int(value * 32767))

    return samples


def save_wav(filename, samples):
    with wave.open(filename, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)

        wav.writeframes(
            struct.pack("<" + "h" * len(samples), *samples)
        )


# =====================================
# AUDIO PLAYBACK
# =====================================

def _play_audio(filename):
    system = platform.system()

    if system == "Darwin":
        subprocess.run(["afplay", filename], check=True)

    elif system == "Windows":
        import winsound
        winsound.PlaySound(
            filename,
            winsound.SND_FILENAME
        )

    elif system == "Linux":
        player = (
            shutil.which("paplay")
            or shutil.which("aplay")
            or shutil.which("ffplay")
        )

        if not player:
            raise RuntimeError(
                "No supported audio player found. "
                "Install aplay, paplay or ffplay."
            )

        if os.path.basename(player) == "ffplay":
            subprocess.run(
                [player, "-nodisp", "-autoexit", "-loglevel", "error", filename],
                check=True
            )
        else:
            subprocess.run([player, filename], check=True)

    else:
        raise RuntimeError(
            f"Audio playback is not supported on {system}."
        )


def _play_samples(samples):
    filename = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as temp:
            filename = temp.name

        save_wav(filename, samples)
        _play_audio(filename)

    finally:
        if filename and os.path.exists(filename):
            os.remove(filename)


# =====================================
# SONG COMPOSER
# =====================================

class Song:

    def __init__(self):
        self.events = []
        self.position = 0
        self.current_instrument = CURRENT_INSTRUMENT

    def instrument(self, name):
        name = name.lower()

        if name not in INSTRUMENTS:
            raise ValueError(f"Unknown instrument: {name}")

        self.current_instrument = name
        return self

    def playnote(self, *notes, beats=1):
        if not notes:
            raise ValueError("Give at least one note.")

        if beats <= 0:
            raise ValueError("Note length must be positive.")

        self.events.append((
            list(notes),
            self.position,
            beats,
            self.current_instrument
        ))

        self.position += beats
        return self

    def note(self, *notes, beats=1):
        return self.playnote(*notes, beats=beats)

    def chord(self, *notes, beats=1):
        if not notes:
            return self

        if beats <= 0:
            raise ValueError("Chord length must be positive.")

        self.events.append((
            list(notes),
            self.position,
            beats,
            self.current_instrument
        ))

        self.position += beats
        return self

    def rest(self, beats=1):
        if beats < 0:
            raise ValueError("Rest cannot be negative.")

        self.position += beats
        return self

    def wait(self, beats=1):
        return self.rest(beats)

    def repeat(self, count=2):
        if count < 1:
            raise ValueError("Repeat count must be at least 1.")

        original_events = list(self.events)
        original_length = self.position

        for repetition in range(1, count):
            for notes, start, beats, inst in original_events:
                self.events.append((
                    list(notes),
                    start + original_length * repetition,
                    beats,
                    inst
                ))

        self.position = original_length * count
        return self

    def play(self):
        samples = render(self.events, self.position)
        _play_samples(samples)

    def export_wav(self, filename="musicode.wav"):
        samples = render(self.events, self.position)
        save_wav(filename, samples)

        print(f"WAV exported: {filename}")

    def export_mp3(self, filename="musicode.mp3"):
        temp = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".wav",
                delete=False
            ) as file:
                temp = file.name

            self.export_wav(temp)

            lame = shutil.which("lame")
            ffmpeg = shutil.which("ffmpeg")

            if lame:
                subprocess.run(
                    [lame, temp, filename],
                    check=True
                )

            elif ffmpeg:
                subprocess.run(
                    [ffmpeg, "-y", "-i", temp, filename],
                    check=True
                )

            elif platform.system() == "Darwin":
                subprocess.run(
                    [
                        "afconvert",
                        "-f", "MP3",
                        "-d", "MP3",
                        temp,
                        filename
                    ],
                    check=True
                )

            else:
                raise RuntimeError(
                    "MP3 export requires LAME or FFmpeg."
                )

            print(f"MP3 exported: {filename}")

        finally:
            if temp and os.path.exists(temp):
                os.remove(temp)

    def export_midi(self, filename="musicode.mid"):
        ticks_per_beat = 480
        track = []

        microseconds = int(60_000_000 / BPM)

        track.append((
            0,
            0,
            bytes([
                0xFF, 0x51, 0x03,
                (microseconds >> 16) & 255,
                (microseconds >> 8) & 255,
                microseconds & 255
            ])
        ))

        last_program = None

        for notes, start, beats, inst in self.events:
            start_tick = int(start * ticks_per_beat)
            end_tick = int((start + beats) * ticks_per_beat)

            program = INSTRUMENTS[inst]

            if program != last_program:
                track.append((
                    start_tick,
                    1,
                    bytes([0xC0, program])
                ))
                last_program = program

            for note in notes:
                number = midi_number(note)

                track.append((
                    start_tick,
                    2,
                    bytes([0x90, number, 90])
                ))

                track.append((
                    end_tick,
                    0,
                    bytes([0x80, number, 0])
                ))

        track.sort(key=lambda event: (event[0], event[1]))

        def variable_length(value):
            buffer = value & 0x7F

            while True:
                value >>= 7

                if value:
                    buffer <<= 8
                    buffer |= ((value & 0x7F) | 0x80)
                else:
                    break

            result = bytearray()

            while True:
                result.append(buffer & 0xFF)

                if buffer & 0x80:
                    buffer >>= 8
                else:
                    break

            return bytes(result)

        track_data = bytearray()
        previous_tick = 0

        for tick, priority, message in track:
            delta = tick - previous_tick
            track_data.extend(variable_length(delta))
            track_data.extend(message)
            previous_tick = tick

        track_data.extend(b"\x00\xFF\x2F\x00")

        with open(filename, "wb") as midi:
            midi.write(b"MThd")
            midi.write(struct.pack(">IHHH", 6, 0, 1, ticks_per_beat))

            midi.write(b"MTrk")
            midi.write(struct.pack(">I", len(track_data)))
            midi.write(track_data)

        print(f"MIDI exported: {filename}")


# =====================================
# GLOBAL MUSIC COMMANDS
# =====================================

def music():
    return Song()


def playnote(*notes, beats=1):
    if not notes:
        raise ValueError("Give at least one note.")

    song = Song()
    song.playnote(*notes, beats=beats)
    song.play()


def play(*notes, duration=DURATION):
    song = Song()
    beats = duration * BPM / 60
    song.chord(*notes, beats=beats)
    song.play()


def rest(beats=1):
    time.sleep(beats * 60 / BPM)


def wait(beats=1):
    rest(beats)


# =====================================
# PUBLIC COMMANDS
# =====================================

__all__ = [
    "Song",
    "music",
    "tempo",
    "instrument",
    "playnote",
    "play",
    "rest",
    "wait",
    "do",
    "re",
    "mi",
    "fa",
    "sol",
    "la",
    "si",
    "ti",
    "frequency",
    "midi_number",
    "INSTRUMENTS"
]


# =====================================
# N14C - 2026
# =====================================
