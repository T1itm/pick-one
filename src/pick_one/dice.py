"""Dice duel game: each player rolls a die, and the highest roll wins."""

import random

MIN_PLAYERS = 2
MAX_PLAYERS = 8
SIDES = 6


def parse_players(text):
    """Split text by commas or new lines, trim spaces, and drop empty names."""
    parts = text.replace("\n", ",").split(",")
    return [part.strip() for part in parts if part.strip()]


def validate_players(players):
    """Return an error message if the player list is not allowed, otherwise None."""
    if len(players) < MIN_PLAYERS:
        return f"Please enter at least {MIN_PLAYERS} players."
    if len(players) > MAX_PLAYERS:
        return f"Please enter at most {MAX_PLAYERS} players."
    if len(set(players)) != len(players):
        return "Player names must be different."
    return None


def roll(rng=random):
    """Roll one six-sided die."""
    return rng.randint(1, SIDES)


def roll_all(players, rng=random):
    """Roll one die for each player and return {name: roll}."""
    return {player: roll(rng) for player in players}


def find_leaders(rolls):
    """Return the players who rolled the highest number."""
    top = max(rolls.values())
    return [player for player, value in rolls.items() if value == top]


def duel(players, rng=random):
    """Roll until there is one winner. Only tied leaders roll again.

    Returns (winner, rounds), where rounds is a list of {name: roll} dicts.
    """
    contenders = list(players)
    rounds = []
    while True:
        rolls = roll_all(contenders, rng)
        rounds.append(rolls)
        leaders = find_leaders(rolls)
        if len(leaders) == 1:
            return leaders[0], rounds
        contenders = leaders


def play(input_fn=input, print_fn=print, rng=random):
    """Ask for player names, run the duel, and show every round."""
    print_fn("\n=== Dice duel ===")
    print_fn(f"Enter {MIN_PLAYERS}-{MAX_PLAYERS} player names separated by commas.")
    while True:
        players = parse_players(input_fn("Players: "))
        error = validate_players(players)
        if error is None:
            break
        print_fn(error)

    winner, rounds = duel(players, rng)
    for number, rolls in enumerate(rounds, start=1):
        if number > 1:
            print_fn(f"Tie! {', '.join(rolls)} roll again.")
        print_fn(f"Round {number}:")
        for player, value in rolls.items():
            print_fn(f"  {player} rolled {value}")
    print_fn(f"Winner: {winner}")
    return winner


def roll_pair(rng=random):
    """Roll two dice and return (die1, die2)."""
    return roll(rng), roll(rng)


def find_lowest(totals):
    """Return the players whose total is the lowest."""
    low = min(totals.values())
    return [player for player, value in totals.items() if value == low]


def duel_lowest_sum(players, rng=random):
    """Roll two dice each; lowest sum loses, ties re-roll. Returns (loser, rounds)."""
    contenders = list(players)
    rounds = []
    while True:
        rolls = {player: roll_pair(rng) for player in contenders}
        rounds.append(rolls)
        totals = {player: sum(dice) for player, dice in rolls.items()}
        losers = find_lowest(totals)
        if len(losers) == 1:
            return losers[0], rounds
        contenders = losers
