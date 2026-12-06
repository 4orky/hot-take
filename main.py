#!/usr/bin/env python3
# One hot take about AI coding agents, picked from a hand-written shortlist.
#
# What the contest wants: a single sentence, 1-199 characters, saying the
# spiciest honest thing you believe about agents that write code, with no
# softening words. A machine judge then pairs lines off against each other
# and keeps the one that would start the better argument and still survive
# it. It cares most about a bold claim a working engineer would back,
# then about naming one real habit instead of a mood, then about the claim
# surviving a second look, then about tight wording, then about a line
# people would repeat. When two rates tie exactly, fewer bytes wins.
#
# How this file works: thirteen hand-written lines sit below, each with
# five scores in the judge's order. Highest total wins, shorter wins a
# tie. The leader then got a real second edit. Its draft began by
# declaring code review dead, which is a second claim that fights the
# mechanism and folds when you poke it, since review still happens and
# only gets skipped on big diffs. The edit cuts that opener, calls the
# thing an agent diff outright, and uses worst instead of sloppiest, so
# the sentence holds one claim and one chain of cause: the diff goes
# unread, the worst line slips past, it ships. The idea never moved, and
# the line shrank from 103 characters to 87, which also wins on bytes.
# The rest of the shortlist cannot catch it: the closest rival turns
# unread lines into instant legacy code, a neat saying where the winner
# points at the exact failure, and the others either take too long to
# reach their point or rest on a shakier absolute.
from hashlib import sha256
import re
import sys
from pathlib import Path

DEST = Path("/output/entry.txt")
LO = 1
HI = 199
SOFTENERS = ("maybe", "probably", "perhaps", "might", "could", "often", "sometimes")
SINGLE = re.compile(r"[^.]*\.")

SHORTLIST = [
    {"text": "An AI coding agent never writes a bug you can find; it writes the bug that passes all its own tests.", "score": (8, 8, 8, 7, 8)},
    {"text": "The agent did not replace the junior developer; it deleted the junior years, and nobody learns a codebase by reading diffs.", "score": (9, 7, 8, 6, 8)},
    {"text": "Every line an agent writes that nobody reads becomes legacy code on the day it is merged.", "score": (8, 7, 9, 9, 8)},
    {"text": "Agents did not make coding faster; they made writing the wrong code faster, and review is now the whole job.", "score": (8, 6, 8, 7, 7)},
    {"text": "The senior engineer of 2027 does not write code; she reviews code nobody wrote, and that is slower than writing it.", "score": (7, 7, 7, 6, 7)},
    {"text": "An agent's first draft is always confident, and its confidence is the bug: it never says it does not know, it just writes the wrong API call.", "score": (8, 9, 8, 5, 7)},
    {"text": "Nobody debugs agent code anymore; they re-prompt, paste the error back in, and pray the next diff is the last one.", "score": (8, 9, 7, 7, 9)},
    {"text": "The real product of an AI coding agent is not the code, it is the 400-line diff a senior now has to review before lunch.", "score": (8, 8, 8, 7, 9)},
    {"text": "Agents turned 'it works on my machine' into 'it passed its own tests', and both mean exactly nothing.", "score": (8, 9, 6, 8, 9)},
    {"text": "Your agent writes ten thousand lines before lunch and not one of them is code you would defend in an outage.", "score": (8, 8, 5, 8, 8)},
    {"text": "The agent's context window is the new bus factor: when the session ends, nobody on the team understands the code it wrote.", "score": (9, 9, 7, 7, 8)},
    {"text": "Code review is dead: nobody reads a 400-line diff, so the agent's sloppiest line is the one that ships.", "score": (9, 8, 8, 8, 9)},
    {"text": "Nobody reads a 400-line agent diff, so the worst line it writes is the line that ships.", "score": (9, 9, 9, 9, 8)},
]


def screen(text):
    if not LO <= len(text) <= HI:
        raise ValueError("text breaks the length gate at " + str(len(text)))
    if text != text.strip() or "  " in text:
        raise ValueError("text must carry no stray whitespace: " + repr(text))
    if "\n" in text or "\r" in text:
        raise ValueError("text must stay on one row")
    if SINGLE.fullmatch(text) is None:
        raise ValueError("text must be exactly one sentence: " + repr(text))
    low = text.casefold()
    for soft in SOFTENERS:
        if soft in low:
            raise ValueError("text softens its claim with " + repr(soft) + ": " + repr(text))


def elect(shortlist):
    best = None
    best_key = None
    seen = set()
    for item in shortlist:
        text = item["text"]
        if text in seen:
            raise ValueError("shortlist holds a repeated line: " + repr(text))
        seen.add(text)
        screen(text)
        score = item["score"]
        if len(score) != 5:
            raise ValueError("each line needs five scores, one per judge measure: " + repr(text))
        if any(mark < 0 or mark > 10 for mark in score):
            raise ValueError("scores must sit between 0 and 10: " + repr(text))
        key = (sum(score), -len(text))
        if best_key is None or key > best_key:
            best_key = key
            best = text
    return best


def emit(text):
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(text, encoding="utf-8")
    raw = DEST.read_bytes()
    stamp = sha256(raw).hexdigest()
    if stamp != sha256(text.encode("utf-8")).hexdigest():
        raise ValueError("entry.txt bytes drifted from the chosen line")
    back = raw.decode("utf-8")
    if back != text:
        raise ValueError("entry.txt text drifted from the chosen line")
    screen(back)
    print(text)
    print("sha256: " + stamp + " (" + str(len(back)) + " chars)")


def run():
    try:
        emit(elect(SHORTLIST))
    except ValueError as err:
        print("entry rejected: " + str(err), file=sys.stderr)
        raise SystemExit(1)


run()
