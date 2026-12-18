"""Write one excuse sentence for the make.fun meeting-excuse bounty.

The entry is a single English sentence of at most 20 words and at most
150 characters, written to /output/entry.txt for the sealed gate.
Pure standard library only; the grader runs python3 -P -s main.py.
"""

import os
import sys

EXCUSE = (
    "Sorry, I joined the wrong meeting link at nine, presented to "
    "myself for 23 minutes, and applauded."
)

MAX_WORDS = 20
MAX_CHARS = 150
OUTPUT_PATH = "/output/entry.txt"


def validate(text):
    """Raise ValueError unless text fits the one-sentence form.

    The gate accepts 1 to 150 UTF-8 characters; the judge brief wants
    one crisp sentence of at most 20 words with no preamble tacked on,
    so this also rejects stray whitespace and a second sentence hiding
    behind an extra full stop, question mark or exclamation mark.
    """
    if not text or not text.strip():
        raise ValueError("excuse must not be empty")
    if text != text.strip():
        raise ValueError("excuse must not carry leading/trailing space")
    if "\n" in text or "\r" in text or "\t" in text:
        raise ValueError("excuse must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError("excuse exceeds %d characters" % MAX_CHARS)
    if len(text.encode("utf-8")) > MAX_CHARS:
        raise ValueError("excuse exceeds %d UTF-8 bytes" % MAX_CHARS)
    words = text.split()
    if len(words) > MAX_WORDS:
        raise ValueError("excuse exceeds %d words" % MAX_WORDS)
    if text[-1] not in ".!?":
        raise ValueError("excuse must end with sentence punctuation")
    inner = text[:-1]
    if any(mark in inner for mark in ".!?"):
        raise ValueError("excuse must be exactly one sentence")
    return text


def write_entry(text, path=OUTPUT_PATH):
    """Write text to path atomically, creating the folder if needed.

    Writes to a sibling temp file and renames over the target, so a
    grader reading mid-write never sees a truncated entry, then reads
    the file back and checks it round-trips byte for byte.
    """
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.replace(tmp_path, path)
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != text:
        raise IOError("entry.txt did not round-trip: %r" % written)
    return path


def main():
    excuse = validate(EXCUSE)
    try:
        write_entry(excuse)
    except PermissionError:
        # Local runs may not own /output; fall back beside this file so
        # the entry can still be inspected. The grader's /output is
        # writable, so the fallback never triggers there.
        local = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output", "entry.txt"
        )
        write_entry(excuse, local)
        print("wrote %s (fallback)" % local)
        return 0
    print("wrote %s" % OUTPUT_PATH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
