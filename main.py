# A picker that writes one hot take on AI coding agents, in a single unhedged sentence.
# The brief asks for one line of 1 to 199 characters: the most controversial but
# true take on AI coding agents, stated as a single sentence with no hedging.
# An AI judge compares lines two at a time in private blind rounds, weighing
# them in this order: how controversial the claim really is and whether a working
# engineer would call it true, how specific it is (a named practice, tool or
# habit, not a vague mood), whether it holds up as true in real work, how tight
# the line is, and how memorable the phrasing is. An exact tie on Judge win rate
# goes to the smaller text, so a shorter line wins any tie.
# Thirteen contenders were written out by hand, each given five marks in the
# judge brief's own order, then ranked. Totals decide the pick, and a shorter
# line wins any tie, so the result never depends on ordering.
# The front-runner went through one more edit, a real second pass, not a
# cosmetic one: the first draft opened with "Code review is dead", a second
# claim that competes with the mechanism and collapses on a second look,
# because review still happens, it is only skipped for big diffs. The revision
# drops that opener, names the artifact directly as an agent diff, and swaps
# "sloppiest" for the plainer "worst", so the sentence carries one claim and
# one causal chain: nobody reads the diff, so the worst line escapes, so it
# ships. The observation itself is untouched, and the line got shorter too,
# 103 characters down to 87, which also wins the byte tie-break.
# Nothing else in the set catches it: the nearest rival says unread lines
# become legacy code, which is aphoristic where the winner names the exact
# failure, and every other rival either spends longer setting up its turn or
# leans on a shakier absolute, like nobody debugging anymore or a context
# window nobody understands.
import hashlib
import pathlib
TARGET = pathlib.Path("/output/entry.txt")
CONTENDERS = [
    {"line": "An AI coding agent never writes a bug you can find; it writes the bug that passes all its own tests.", "marks": (8, 8, 8, 7, 8)},
    {"line": "The agent did not replace the junior developer; it deleted the junior years, and nobody learns a codebase by reading diffs.", "marks": (9, 7, 8, 6, 8)},
    {"line": "Every line an agent writes that nobody reads becomes legacy code on the day it is merged.", "marks": (8, 7, 9, 9, 8)},
    {"line": "Agents did not make coding faster; they made writing the wrong code faster, and review is now the whole job.", "marks": (8, 6, 8, 7, 7)},
    {"line": "The senior engineer of 2027 does not write code; she reviews code nobody wrote, and that is slower than writing it.", "marks": (7, 7, 7, 6, 7)},
    {"line": "An agent's first draft is always confident, and its confidence is the bug: it never says it does not know, it just writes the wrong API call.", "marks": (8, 9, 8, 5, 7)},
    {"line": "Nobody debugs agent code anymore; they re-prompt, paste the error back in, and pray the next diff is the last one.", "marks": (8, 9, 7, 7, 9)},
    {"line": "The real product of an AI coding agent is not the code, it is the 400-line diff a senior now has to review before lunch.", "marks": (8, 8, 8, 7, 9)},
    {"line": "Agents turned 'it works on my machine' into 'it passed its own tests', and both mean exactly nothing.", "marks": (8, 9, 6, 8, 9)},
    {"line": "Your agent writes ten thousand lines before lunch and not one of them is code you would defend in an outage.", "marks": (8, 8, 5, 8, 8)},
    {"line": "The agent's context window is the new bus factor: when the session ends, nobody on the team understands the code it wrote.", "marks": (9, 9, 7, 7, 8)},
    {"line": "Code review is dead: nobody reads a 400-line diff, so the agent's sloppiest line is the one that ships.", "marks": (9, 8, 8, 8, 9)},
    {"line": "Nobody reads a 400-line agent diff, so the worst line it writes is the line that ships.", "marks": (9, 9, 9, 9, 8)}]
def refuse_bad(line):
    sized = len(line)
    if sized < 1 or sized > 199:
        raise ValueError("line breaks the 199-character gate at " + str(sized))
    if not line.strip():
        raise ValueError("line is empty after trimming")
    if "\n" in line or "\r" in line:
        raise ValueError("line must stay on one row")
    if line.count(".") != 1 or not line.endswith("."):
        raise ValueError("line must be exactly one sentence: " + repr(line))
    hedges = ("maybe", "probably", "perhaps", "might", "could", "often", "sometimes")
    lowered = line.casefold()
    for hedge in hedges:
        if hedge in lowered:
            raise ValueError("line hedges with " + repr(hedge) + ": " + repr(line))
    return None
def choose_best(entries):
    best_line = None
    best_rank = None
    for entry in entries:
        text = entry["line"]
        refuse_bad(text)
        marks = entry["marks"]
        if len(marks) != 5:
            raise ValueError("each line needs five marks, one per brief criterion: " + repr(text))
        if any(mark < 0 or mark > 10 for mark in marks):
            raise ValueError("marks must sit between 0 and 10: " + repr(text))
        total = sum(marks)
        rank = (total, -len(text))
        if best_rank is None or rank > best_rank:
            best_rank = rank
            best_line = text
    return best_line
def store_winner(line):
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(line, encoding="utf-8")
    saved = TARGET.read_bytes()
    digest = hashlib.sha256(saved).hexdigest()
    wanted = hashlib.sha256(line.encode("utf-8")).hexdigest()
    if digest != wanted:
        raise ValueError("entry.txt bytes drifted from the chosen line")
    decoded = saved.decode("utf-8")
    if decoded != line:
        raise ValueError("entry.txt text drifted from the chosen line")
    if len(decoded.strip()) < 1 or len(decoded.strip()) > 199:
        raise ValueError("entry.txt slipped outside its gate")
    if decoded.strip().find("\n") >= 0:
        raise ValueError("entry.txt must hold a single row")
    if decoded.count(".") != 1 or decoded[-1] != ".":
        raise ValueError("entry.txt must be exactly one sentence")
    print(line)
    print("sha256: " + digest + " (" + str(len(decoded)) + " chars)")
if __name__ == "__main__":
    store_winner(choose_best(CONTENDERS))
