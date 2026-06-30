# py-pocket-morse

`py-pocket-morse` is a tiny dependency-free Python CLI for encoding and
decoding Morse code. It uses spaces between letters and `/` between words.

## Usage

Run directly from the repository:

```sh
python3 pocket_morse.py encode "hello/world"
```

Output:

```text
.... . .-.. .-.. --- / .-- --- .-. .-.. -..
```

Decode slash-separated words:

```sh
python3 pocket_morse.py decode ".... . .-.. .-.. --- / .-- --- .-. .-.. -.."
```

Output:

```text
HELLO WORLD
```

Print a simple timing plan. One dit is `--unit-ms`; dahs are three units,
intra-letter gaps are one unit, letter gaps are three units, and word gaps are
seven units.

```sh
python3 pocket_morse.py plan SOS --unit-ms 80
```

## Install as a Local Command

This project has no runtime dependencies. From the repository root:

```sh
python3 -m pip install .
pocket-morse encode "ready 5"
```

## Notes

- Text input is uppercased when decoded.
- Unsupported characters or Morse tokens fail with a short error message.
- If no argument text is provided, commands read from standard input.
