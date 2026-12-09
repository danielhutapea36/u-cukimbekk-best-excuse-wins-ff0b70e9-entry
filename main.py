#!/usr/bin/env python3
"""Best Excuse Wins — one-line deadline excuse writer.

Reads nothing, takes no input, writes exactly one sentence to
``/output/entry.txt`` (or ``$MAKEFUN_OUTPUT_DIR/entry.txt``): the funniest
excuse for missing a deadline this author could come up with, then proves
the file it just wrote is byte-identical to what it meant to write.

The line is assembled from three pieces so the joke's shape is visible in
the code: the setup (the document and the brain share a 9am deadline),
the turn (the brain keeps the same hours), and the punch (the brain works
from home on Fridays). The humour is the turn: a deadline is a time, and
the excuse treats the brain as a colleague with its own working pattern.

Gate (from the bounty RULES.txt): UTF-8, 1-140 characters, a single line,
not only whitespace. ``--self-test`` runs the gate against a table of
edge cases and reports pass/fail for each.
"""

import os
import sys

MIN_CHARS = 1
MAX_CHARS = 140
OUTPUT_NAME = "entry.txt"

# The excuse, in three beats: setup, shared deadline, punchline.
SETUP = "The document was due at nine,"
SHARED_DEADLINE = "my brain was due at nine too,"
PUNCH = "but my brain works from home on Fridays."


def build_line():
    """Join the three beats into the single-sentence excuse."""
    return " ".join((SETUP, SHARED_DEADLINE, PUNCH))


def gate_problems(text):
    """Return a list of gate violations for *text* (empty means it passes).

    Checks, in the order the gate states them: one line, 1-140 chars,
    not only whitespace, no control characters, and it must contain a
    letter (a line of bare digits is not an excuse).
    """
    problems = []
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(
            "length %d outside %d-%d" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        problems.append("only whitespace")
    if any(ord(ch) < 32 for ch in text):
        problems.append("contains a control character")
    if not any(ch.isalpha() for ch in text):
        problems.append("contains no letters")
    return problems


def output_dir():
    """Where entry.txt goes: $MAKEFUN_OUTPUT_DIR, else ./output."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return chosen or os.path.join(os.getcwd(), "output")


def write_entry(line, directory):
    """Write *line* to entry.txt in *directory* and read it back.

    Raises SystemExit with a message on any failure; returns the number
    of bytes written on success. The read-back compares raw bytes, so a
    silent encoding or newline change cannot slip through.
    """
    problems = gate_problems(line)
    if problems:
        raise SystemExit("line fails the gate: " + "; ".join(problems))
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, OUTPUT_NAME)
    raw = line.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(raw)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != raw:
        raise SystemExit("read-back mismatch: file differs from the line")
    return len(raw)


SELF_TEST_CASES = [
    ("the line itself", build_line(), []),
    ("empty string", "", ["length 0 outside 1-140", "only whitespace",
                          "contains no letters"]),
    ("whitespace only", "   ", ["only whitespace", "contains no letters"]),
    ("over the limit", "x" * 141, ["length 141 outside 1-140"]),
    ("at the limit", "y" * 140, []),
    ("two lines", "one\ntwo", ["more than one line",
                              "contains a control character"]),
    ("tab inside", "a\tb", ["contains a control character"]),
    ("digits only", "12345", ["contains no letters"]),
    ("one letter", "z", []),
    ("padded line", "  padded  ", []),
]


def run_self_tests():
    """Run every gate edge case; return the number that failed."""
    failures = 0
    for name, sample, expected in SELF_TEST_CASES:
        found = gate_problems(sample)
        if found == expected:
            print("ok   %s" % name)
        else:
            failures += 1
            print("FAIL %s: got %r, want %r" % (name, found, expected))
    print("%d/%d self-tests passed" % (len(SELF_TEST_CASES) - failures,
                                        len(SELF_TEST_CASES)))
    return failures


def main(argv):
    if "--self-test" in argv:
        return 1 if run_self_tests() else 0
    line = build_line()
    size = write_entry(line, output_dir())
    print("wrote %d bytes to %s" % (size, os.path.join(output_dir(),
                                                      OUTPUT_NAME)))
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
