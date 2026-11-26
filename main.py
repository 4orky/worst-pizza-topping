"""Worst-pizza-topping entry for make.fun.

Fourteen hand-written one-line pitches compete, and the best one is
written to /output/entry.txt.

What the house judge rewards, in order of importance:
  1. the topping is plainly dreadful on a named pizza
  2. the line lands a genuine joke with an unexpected twist
  3. it reads as one sentence, a single sales pitch
  4. it paints one sharp, concrete picture
  5. it sounds like a real person hawking it, filler-free

Every candidate is scored 0-5 on each of the five points, in the
judge's order. The weights are 5, 4, 3, 2, 1, and the highest
weighted total wins; the earliest candidate wins any exact tie, so
the result is fully deterministic.

Revision pass on the winner (glitter): the first draft said "then
it is in your carpet, your laundry, and your next three
relationships". That verb is static -- the three-item escalation
deserves a verb that carries the invasion. The revised line says
"then it moves into your carpet, your laundry, and your next three
relationships": one verb personifies the glitter as an unwanted
tenant and makes carpet, laundry and relationships a single
escalating move-in. Nothing else changed.

Offline and self-contained: no network calls, no outside input, no
randomness. The program checks its own output the way the sealed
scorer does (UTF-8, 1-200 characters, a single line, not only
whitespace) before writing the file, then reads the file back and
refuses to report success unless the bytes on disk are exactly the
chosen entry."""

import argparse, hashlib, sys
from pathlib import Path

WEIGHTS = [5, 4, 3, 2, 1]
OK = 0
FAIL = 1

# Candidates, one per line: the pitch, then its five 0-5 ratings in
# the judge's order, separated by "|".
CANDIDATE_BLOCK = """\
Try our new glitter pizza: festive for exactly four seconds, then it moves into your carpet, your laundry, and your next three relationships. | 5 5 5 5 5
This week's special is a pizza topped with a single parking ticket: it was free to order, and it will cost you eighty dollars by Friday. | 5 5 5 4 5
Try our pizza topped with a smoke alarm battery: it beeps every thirty seconds, nobody can reach it, and it never actually dies. | 5 4 5 5 5
Try our new pizza topped with a jury duty summons: it arrives late, ruins your whole week, and you still have to show up for it. | 5 4 5 4 5
Try our pizza topped with a CAPTCHA: it asks you to prove you're human, shows you nine blurry traffic lights, and still won't let you eat. | 4 5 5 5 4
This week's special: a pizza topped with your ex's mixtape: every song is about you, none of them are kind, and it skips right at the good part. | 4 5 5 4 5
This week's special: a pizza topped with your landlord's quick visit — it shows up unannounced, inspects everything, and leaves a list. | 4 5 5 4 4
Introducing the Terms and Conditions pizza: nobody reads the topping, everybody agrees to it, and it owns your leftovers forever. | 4 5 5 3 4
Our new pizza is topped with a dentist's waiting-room magazine from 2009: the cheese is older than the articles, and the crossword is already finished in pen. | 4 4 5 5 4
Our new pizza comes topped with a gym membership: you pay for it every month, you never use it, and it judges you from the fridge. | 4 4 5 4 5
Introducing the software-update pizza: it restarts halfway through dinner, changes everything you liked, and asks you to rate the experience. | 4 4 5 4 5
Our new pizza comes topped with a hotel Bible: complimentary, impossible to finish, and it judges every slice you take. | 4 4 5 4 5
Our new topping is wet cardboard: it arrives soggy, tastes of nothing, and somehow still costs extra. | 4 2 5 3 4
Our pizza now comes with a Monday topping: it shows up too early, lasts all week, and nobody ever asked for it. | 3 3 5 2 5"""


def parse(block):
    entries = []
    for raw in block.strip().splitlines():
        text, tail = raw.rsplit("|", 1)
        marks = [int(piece) for piece in tail.split()]
        entries.append((text.strip(), marks))
    return entries


def score(marks):
    points = 0
    for weight, mark in zip(WEIGHTS, marks):
        points += weight * mark
    return points


def choose(entries):
    best_index = 0
    best_points = -1
    for index, (text, marks) in enumerate(entries):
        points = score(marks)
        if points > best_points:
            best_points = points
            best_index = index
    return best_index, entries[best_index][0], best_points


def valid(text):
    if text != text.strip():
        return False
    if len(text) < 1 or len(text) > 200:
        return False
    return "\n" not in text and "\r" not in text


def run():
    parser = argparse.ArgumentParser(
        description="Pick the best worst-pizza-topping one-liner.")
    parser.add_argument(
        "--list", action="store_true",
        help="print every candidate with its weighted score and exit")
    args = parser.parse_args()

    entries = parse(CANDIDATE_BLOCK)
    if args.list:
        for text, marks in entries:
            print(f"{score(marks):3d}  {text}")
        return OK

    index, text, points = choose(entries)
    if not valid(text):
        print("self-check failed: entry is not a valid one-liner",
              file=sys.stderr)
        return FAIL

    path = Path("/output/entry.txt")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if path.read_text(encoding="utf-8") != text:
        print("self-check failed: written file differs from entry",
              file=sys.stderr)
        return FAIL
    digest = hashlib.sha256(bytes(text, "utf-8")).hexdigest()
    # Only the winning line goes to stdout; the audit trail goes to
    # stderr, keeping the printed output exactly the entry itself.
    sys.stderr.write(
        f"picked candidate {index + 1} of {len(entries)}, "
        f"weighted score {points}\n")
    sys.stderr.write(f"sha256: {digest}\n")
    sys.stdout.write(text + "\n")
    return OK


if __name__ == "__main__":
    raise SystemExit(run())
