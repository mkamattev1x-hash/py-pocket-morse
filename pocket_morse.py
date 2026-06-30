"""Pocket Morse: a tiny dependency-free Morse code CLI."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable, Sequence


_CODE_TABLE = """
A .- B -... C -.-. D -.. E . F ..-. G --. H .... I .. J .---
K -.- L .-.. M -- N -. O --- P .--. Q --.- R .-. S ... T -
U ..- V ...- W .-- X -..- Y -.-- Z --..
0 ----- 1 .---- 2 ..--- 3 ...-- 4 ....- 5 ..... 6 -.... 7 --... 8 ---.. 9 ----.
. .-.-.- , --..-- ? ..--.. ! -.-.-- : ---... ; -.-.-. ' .----.
" .-..-. - -....- ( -.--. ) -.--.- & .-... @ .--.-.
""".split()

MORSE = dict(zip(_CODE_TABLE[0::2], _CODE_TABLE[1::2]))
TEXT = {code: char for char, code in MORSE.items()}


def encode(message: str) -> str:
    words = message.upper().replace("/", " ").split()
    return " / ".join(
        " ".join(_translate(MORSE, char, "character") for char in word)
        for word in words
    )


def decode(signal: str) -> str:
    return " ".join(
        "".join(_translate(TEXT, token, "Morse token") for token in word)
        for word in _split_morse_words(signal)
    )


def timing_events(signal: str) -> list[tuple[str, int, str]]:
    events: list[tuple[str, int, str]] = []
    words = _split_morse_words(signal)

    for word_index, word in enumerate(words):
        for letter_index, letter in enumerate(word):
            for mark_index, mark in enumerate(letter):
                if mark == ".":
                    events.append(("tone", 1, "dit ."))
                elif mark == "-":
                    events.append(("tone", 3, "dah -"))
                else:
                    raise ValueError(f"bad mark {mark!r} in Morse token {letter!r}")

                if mark_index < len(letter) - 1:
                    events.append(("gap", 1, "inside letter"))

            if letter_index < len(word) - 1:
                events.append(("gap", 3, "between letters"))

        if word_index < len(words) - 1:
            events.append(("gap", 7, "between words"))

    return events


def format_plan(events: Iterable[tuple[str, int, str]], unit_ms: int) -> str:
    if unit_ms <= 0:
        raise ValueError("--unit-ms must be a positive integer")

    rows = [
        f"{index:02d} {kind:<5} {units:>2}u {units * unit_ms:>4} {note}"
        for index, (kind, units, note) in enumerate(events, start=1)
    ]
    return "\n".join(["#  kind  units  ms   note", *rows])


def _translate(table: dict[str, str], key: str, label: str) -> str:
    try:
        return table[key]
    except KeyError as exc:
        raise ValueError(f"cannot translate unsupported {label} {key!r}") from exc


def _split_morse_words(signal: str) -> list[list[str]]:
    words: list[list[str]] = []
    current: list[str] = []

    for token in signal.replace("/", " / ").split():
        if token == "/":
            if current:
                words.append(current)
            current = []
            continue
        current.append(token)

    return [*words, current] if current else words


def _read_input(parts: Sequence[str]) -> str:
    if parts:
        return " ".join(parts).strip()

    data = sys.stdin.read().strip()
    if not data:
        raise ValueError("provide text/code as arguments or pipe it on stdin")
    return data


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pocket-morse",
        description="Encode, decode, and time tiny Morse messages.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    for command, help_text in (
        ("encode", "turn text into Morse"),
        ("decode", "turn Morse into text"),
    ):
        command_parser = subparsers.add_parser(command, help=help_text)
        command_parser.add_argument("payload", nargs="*")

    plan_parser = subparsers.add_parser("plan", help="print a tone/gap timing plan")
    plan_parser.add_argument("payload", nargs="*", help="text, unless --from-morse is used")
    plan_parser.add_argument("--from-morse", action="store_true", help="plan existing Morse")
    plan_parser.add_argument("--unit-ms", type=int, default=80, help="milliseconds per dit")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        payload = _read_input(args.payload)
        if args.command == "encode":
            print(encode(payload))
        elif args.command == "decode":
            print(decode(payload))
        elif args.command == "plan":
            signal = payload if args.from_morse else encode(payload)
            print(signal)
            print(format_plan(timing_events(signal), args.unit_ms))
    except ValueError as exc:
        parser.exit(2, f"pocket-morse: {exc}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
