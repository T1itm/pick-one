"""Ladder game: match each player to a result by following a random ladder."""

import random
import unicodedata
from typing import Callable, Optional

MIN_PLAYERS = 2
MAX_PLAYERS = 10
DEFAULT_ROWS = 8
RUNG_PROB = 0.5
CELL = 8  # screen columns per ladder line
MAX_LABEL_WIDTH = CELL - 1  # longest name/result that still fits in one cell


def display_width(text: str) -> int:
    """Return how many terminal columns the text takes (wide characters count as 2)."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def pad(text: str, width: int = CELL) -> str:
    """Pad text with spaces on the right up to the given display width."""
    return text + " " * max(width - display_width(text), 0)


def parse_items(text: str) -> list[str]:
    """Split text by commas and trim spaces. Empty items are kept so they can be reported."""
    return [item.strip() for item in text.split(",")]


def _validate_label_width(labels: list[str], kind: str) -> None:
    for label in labels:
        if display_width(label) > MAX_LABEL_WIDTH:
            raise ValueError(
                f"{kind} '{label}' is too long (max {MAX_LABEL_WIDTH} columns; "
                "a Korean character counts as 2)."
            )


def validate_names(names: list[str]) -> list[str]:
    """Return the names if valid, otherwise raise ValueError."""
    if not MIN_PLAYERS <= len(names) <= MAX_PLAYERS:
        raise ValueError(f"Please enter {MIN_PLAYERS}-{MAX_PLAYERS} players.")
    if any(not name for name in names):
        raise ValueError("A name is empty.")
    if len(set(names)) != len(names):
        raise ValueError("Names must be different from each other.")
    _validate_label_width(names, "Name")
    return names


def validate_results(results: list[str], count: int) -> list[str]:
    """Return the results if valid, otherwise raise ValueError."""
    if len(results) != count:
        raise ValueError(f"Please enter exactly {count} results (one per player).")
    if any(not result for result in results):
        raise ValueError("A result is empty.")
    _validate_label_width(results, "Result")
    return results


def build_ladder(
    count: int, rows: int = DEFAULT_ROWS, rng: Optional[random.Random] = None
) -> list[list[bool]]:
    """Build a random ladder. ladder[r][i] is True if a rung joins line i and i + 1 in row r.

    Two rungs are never placed side by side, so every path is unambiguous.
    """
    rng = rng or random.Random()
    ladder = []
    for _ in range(rows):
        row = []
        for i in range(count - 1):
            left_rung_exists = i > 0 and row[i - 1]
            row.append(not left_rung_exists and rng.random() < RUNG_PROB)
        ladder.append(row)
    return ladder


def trace(ladder: list[list[bool]], start: int) -> int:
    """Follow the ladder from the top line `start` and return the bottom line reached."""
    pos = start
    for row in ladder:
        if pos < len(row) and row[pos]:
            pos += 1
        elif pos > 0 and row[pos - 1]:
            pos -= 1
    return pos


def compute_outcomes(ladder: list[list[bool]], count: int) -> list[int]:
    """Return the bottom line reached by each top line, in order."""
    return [trace(ladder, start) for start in range(count)]


def render(ladder: list[list[bool]], names: list[str], results: list[str]) -> str:
    """Draw the ladder as text, with names on top and results at the bottom."""
    lines = ["".join(pad(name) for name in names).rstrip()]
    for row in ladder:
        line = ""
        for i in range(len(names)):
            line += "|"
            if i < len(row):
                line += ("-" if row[i] else " ") * (CELL - 1)
        lines.append(line)
    lines.append("".join(pad(result) for result in results).rstrip())
    return "\n".join(lines)


def _ask_until_valid(
    prompt: str,
    check: Callable[[list[str]], list[str]],
    input_fn: Callable[[str], str],
    print_fn: Callable[[str], None],
) -> list[str]:
    while True:
        try:
            return check(parse_items(input_fn(prompt)))
        except ValueError as error:
            print_fn(f"Invalid input: {error}")


def play(
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
    rng: Optional[random.Random] = None,
) -> dict[str, str]:
    """Ask for players and results, draw the ladder, and show who gets what."""
    print_fn("\n=== Ladder ===")
    names = _ask_until_valid(
        f"Enter {MIN_PLAYERS}-{MAX_PLAYERS} names separated by commas: ",
        validate_names,
        input_fn,
        print_fn,
    )
    count = len(names)
    results = _ask_until_valid(
        f"Enter {count} results separated by commas: ",
        lambda items: validate_results(items, count),
        input_fn,
        print_fn,
    )

    ladder = build_ladder(count, rng=rng)
    outcomes = compute_outcomes(ladder, count)

    print_fn("\n" + render(ladder, names, results) + "\n")
    matched = {}
    for name, end in zip(names, outcomes):
        matched[name] = results[end]
        print_fn(f"{name} -> {results[end]}")
    return matched
