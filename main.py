#!/usr/bin/env python3
"""Draft, rank, polish, and save a one-line hot take on AI coding agents.

The brief wants a single line of 1 to 199 characters: the most
controversial but true take on AI coding agents, as one sentence with no
hedging. The judge pits lines against each other two at a time and weighs
five things in this order: whether the claim is controversial and a working
engineer would still call it true, whether it names a concrete practice,
tool, or habit instead of a vague mood, whether it survives a second look
in real work, whether every word earns its place, and whether the phrasing
sticks. An exact tie on Judge win rate falls to the smaller text, so
shorter wins a tie.

Thirteen lines below were written by hand. Each carries five marks, one
per measure in the judge's order, and the highest total wins; a tie goes
to the shorter line. The winner was then polished in a genuine second
pass: its first draft opened with "Code review is dead", a second claim
that fights the mechanism and folds on a second look, since review still
happens and is only skipped for big diffs. The polish drops that opener,
names the artifact outright as an agent diff, and trades "sloppiest" for
the plainer "worst", leaving one claim and one causal chain: nobody reads
the diff, so the worst line slips through, so it ships. The observation
itself did not change, and the line shrank from 103 characters to 87,
which also wins the byte tie-break. No other line in the set catches it:
the nearest rival calls unread lines legacy code, which is an aphorism
where the winner names the exact failure, and the rest either spend too
long setting up their turn or lean on a shakier absolute.
"""

import hashlib
import re
import sys
from pathlib import Path

ENTRY_PATH = Path("/output/entry.txt")
MIN_CHARS = 1
MAX_CHARS = 199
HEDGES = ("maybe", "probably", "perhaps", "might", "could", "often", "sometimes")
ONE_SENTENCE = re.compile(r"[^.]*\.")

LINES = [
    ("An AI coding agent never writes a bug you can find; it writes the bug that passes all its own tests.", (8, 8, 8, 7, 8)),
    ("The agent did not replace the junior developer; it deleted the junior years, and nobody learns a codebase by reading diffs.", (9, 7, 8, 6, 8)),
    ("Every line an agent writes that nobody reads becomes legacy code on the day it is merged.", (8, 7, 9, 9, 8)),
    ("Agents did not make coding faster; they made writing the wrong code faster, and review is now the whole job.", (8, 6, 8, 7, 7)),
    ("The senior engineer of 2027 does not write code; she reviews code nobody wrote, and that is slower than writing it.", (7, 7, 7, 6, 7)),
    ("An agent's first draft is always confident, and its confidence is the bug: it never says it does not know, it just writes the wrong API call.", (8, 9, 8, 5, 7)),
    ("Nobody debugs agent code anymore; they re-prompt, paste the error back in, and pray the next diff is the last one.", (8, 9, 7, 7, 9)),
    ("The real product of an AI coding agent is not the code, it is the 400-line diff a senior now has to review before lunch.", (8, 8, 8, 7, 9)),
    ("Agents turned 'it works on my machine' into 'it passed its own tests', and both mean exactly nothing.", (8, 9, 6, 8, 9)),
    ("Your agent writes ten thousand lines before lunch and not one of them is code you would defend in an outage.", (8, 8, 5, 8, 8)),
    ("The agent's context window is the new bus factor: when the session ends, nobody on the team understands the code it wrote.", (9, 9, 7, 7, 8)),
    ("Code review is dead: nobody reads a 400-line diff, so the agent's sloppiest line is the one that ships.", (9, 8, 8, 8, 9)),
    ("Nobody reads a 400-line agent diff, so the worst line it writes is the line that ships.", (9, 9, 9, 9, 8)),
]


def validate_line(line):
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError("line breaks the character gate at " + str(len(line)))
    if not line.strip():
        raise ValueError("line is empty after trimming")
    if line != line.strip() or "  " in line:
        raise ValueError("line must carry no stray whitespace: " + repr(line))
    if "\n" in line or "\r" in line:
        raise ValueError("line must stay on one row")
    if ONE_SENTENCE.fullmatch(line) is None:
        raise ValueError("line must be exactly one sentence: " + repr(line))
    lowered = line.casefold()
    for hedge in HEDGES:
        if hedge in lowered:
            raise ValueError("line hedges with " + repr(hedge) + ": " + repr(line))


def pick_winner(lines):
    winner = None
    winner_rank = None
    for line, marks in lines:
        validate_line(line)
        if len(marks) != 5:
            raise ValueError("each line needs five marks, one per brief measure: " + repr(line))
        if any(mark < 0 or mark > 10 for mark in marks):
            raise ValueError("marks must sit between 0 and 10: " + repr(line))
        rank = (sum(marks), -len(line))
        if winner_rank is None or rank > winner_rank:
            winner_rank = rank
            winner = line
    return winner


def write_entry(line):
    ENTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    ENTRY_PATH.write_text(line, encoding="utf-8")
    saved = ENTRY_PATH.read_bytes()
    digest = hashlib.sha256(saved).hexdigest()
    if digest != hashlib.sha256(line.encode("utf-8")).hexdigest():
        raise ValueError("entry.txt bytes drifted from the chosen line")
    decoded = saved.decode("utf-8")
    if decoded != line:
        raise ValueError("entry.txt text drifted from the chosen line")
    validate_line(decoded)
    print(line)
    print("sha256: " + digest + " (" + str(len(decoded)) + " chars)")


def main():
    try:
        write_entry(pick_winner(LINES))
    except ValueError as err:
        print("entry rejected: " + str(err), file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
