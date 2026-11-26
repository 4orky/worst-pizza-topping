#!/usr/bin/env python3
"""Worst pizza topping entry for make.fun.

Picks one original one-line pitch for a terrible pizza topping from
fourteen hand-written candidates and writes it to /output/entry.txt.

The brief (house judge, most important first):
  1. pitches a terrible pizza topping (names a pizza and a topping,
     makes the topping sound awful)
  2. is funny (a real joke with a surprising turn, not just a gross-out)
  3. is a single line (one sentence that reads as a pitch)
  4. is vivid and specific (a concrete image or detail)
  5. sounds like a person selling it (clean wording, no filler)

Every candidate carries a 0-5 rating for each of the five points.
The weights are 5, 4, 3, 2, 1, matching the judge's priority order.
The highest weighted total wins; an exact tie goes to the earlier
candidate, so the result is fully deterministic.

Revision pass on the winner (candidate 1, glitter): the first draft
said "then it is in your carpet, your laundry, and your next three
relationships". That verb is static -- the three-item escalation
deserves a verb that carries the invasion. The revised line says
"then it moves into your carpet, your laundry, and your next three
relationships": one verb personifies the glitter as an unwanted
tenant and makes carpet, laundry and relationships a single
escalating move-in. Nothing else changed.

No network, no external input, no randomness. The program checks its
own output the way the sealed scorer does (UTF-8, 1-200 characters,
a single line, not only whitespace) before writing the file, then
reads the file back and refuses to report success unless the bytes
on disk are exactly the chosen entry.
"""

import argparse
import hashlib
import sys
from pathlib import Path

# Weights for the five judge criteria, in the judge's priority order.
CRITERION_WEIGHTS = (5, 4, 3, 2, 1)

# Fourteen original candidates: (text, (terrible, funny, single,
# vivid, sales-voice)). Ratings are 0-5 per criterion.
CANDIDATES = [
    (
        "Try our new glitter pizza: festive for exactly four seconds, "
        "then it moves into your carpet, your laundry, and your next "
        "three relationships.",
        (5, 5, 5, 5, 5),
    ),
    (
        "This week's special is a pizza topped with a single parking "
        "ticket: it was free to order, and it will cost you eighty "
        "dollars by Friday.",
        (5, 5, 5, 4, 5),
    ),
    (
        "Try our pizza topped with a smoke alarm battery: it beeps "
        "every thirty seconds, nobody can reach it, and it never "
        "actually dies.",
        (5, 4, 5, 5, 5),
    ),
    (
        "Try our new pizza topped with a jury duty summons: it arrives "
        "late, ruins your whole week, and you still have to show up "
        "for it.",
        (5, 4, 5, 4, 5),
    ),
    (
        "Try our pizza topped with a CAPTCHA: it asks you to prove "
        "you're human, shows you nine blurry traffic lights, and still "
        "won't let you eat.",
        (4, 5, 5, 5, 4),
    ),
    (
        "This week's pizza is topped with your ex's mixtape: every song "
        "is about you, none of them are kind, and it skips right at the "
        "good part.",
        (4, 5, 5, 4, 5),
    ),
    (
        "This week's special: a pizza topped with your landlord's quick "
        "visit \u2014 it shows up unannounced, inspects everything, and "
        "leaves a list.",
        (4, 5, 5, 4, 4),
    ),
    (
        "Introducing the Terms and Conditions pizza: nobody reads the "
        "topping, everybody agrees to it, and it owns your leftovers "
        "forever.",
        (4, 5, 5, 3, 4),
    ),
    (
        "Our new pizza is topped with a dentist's waiting-room magazine "
        "from 2009: the cheese is older than the articles, and the "
        "crossword is already finished in pen.",
        (4, 4, 5, 5, 4),
    ),
    (
        "Our new pizza comes topped with a gym membership: you pay for "
        "it every month, you never use it, and it judges you from the "
        "fridge.",
        (4, 4, 5, 4, 5),
    ),
    (
        "Introducing the software-update pizza: it restarts halfway "
        "through dinner, changes everything you liked, and asks you to "
        "rate the experience.",
        (4, 4, 5, 4, 5),
    ),
    (
        "Our new pizza comes topped with a hotel Bible: complimentary, "
        "impossible to finish, and it judges every slice you take.",
        (4, 4, 5, 4, 5),
    ),
    (
        "Our new topping is wet cardboard: it arrives soggy, tastes of "
        "nothing, and somehow still costs extra.",
        (4, 2, 5, 3, 4),
    ),
    (
        "Our pizza now comes with a Monday topping: it shows up too "
        "early, lasts all week, and nobody ever asked for it.",
        (3, 3, 5, 2, 5),
    ),
]


def weighted_total(ratings):
    """Weighted total for one candidate's ratings."""
    return sum(w * r for w, r in zip(CRITERION_WEIGHTS, ratings))


def pick_best(candidates):
    """Return (index, text, total) of the best candidate.

    Strictly greater totals replace the leader, so the earliest
    candidate wins any tie.
    """
    best_index, best_text, best_total = -1, "", -1
    for index, (text, ratings) in enumerate(candidates):
        total = weighted_total(ratings)
        if total > best_total:
            best_index, best_text, best_total = index, text, total
    return best_index, best_text, best_total


def check_entry(text):
    """Gate the chosen line the way the sealed scorer does."""
    if not text.strip():
        return "entry is blank"
    if text.strip() != text:
        return "entry has surrounding whitespace"
    if not 1 <= len(text) <= 200:
        return "entry is %d characters, outside 1..200" % len(text)
    if "\n" in text or "\r" in text:
        return "entry is not a single line"
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Pick the best worst-pizza-topping one-liner.")
    parser.add_argument(
        "--list", action="store_true",
        help="print every candidate with its weighted score and exit")
    args = parser.parse_args()

    if args.list:
        for index, (text, ratings) in enumerate(CANDIDATES):
            print("%2d. [%d] %s" % (index + 1, weighted_total(ratings), text))
        return 0

    index, text, total = pick_best(CANDIDATES)
    problem = check_entry(text)
    if problem is not None:
        print("self-check failed: %s" % problem, file=sys.stderr)
        return 1

    output_path = Path("/output/entry.txt")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8")
    written = output_path.read_text(encoding="utf-8")
    if written != text:
        print("self-check failed: written file differs from entry",
              file=sys.stderr)
        return 1
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    # stdout carries only the winning line; the audit trail goes to
    # stderr so the program's printed output is exactly the entry.
    print("picked candidate %d of %d, weighted score %d"
          % (index + 1, len(CANDIDATES), total), file=sys.stderr)
    print("sha256: %s" % digest, file=sys.stderr)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
