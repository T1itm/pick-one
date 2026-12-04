import random

from pick_one.dice import (
    duel,
    duel_lowest_sum,
    find_leaders,
    parse_players,
    play,
    roll,
    validate_players,
)


class FakeRng:
    """Returns the given numbers in order, so tests know every roll."""

    def __init__(self, values):
        self.values = iter(values)

    def randint(self, low, high):
        return next(self.values)


def test_parse_players_splits_and_trims():
    assert parse_players(" Dongjun, Seungho ,\nMinsu,, ") == ["Dongjun", "Seungho", "Minsu"]


def test_validate_players_checks_count_and_duplicates():
    assert validate_players(["A"]) == "Please enter at least 2 players."
    assert validate_players([str(n) for n in range(9)]) == "Please enter at most 8 players."
    assert validate_players(["A", "A"]) == "Player names must be different."
    assert validate_players(["A", "B"]) is None


def test_roll_is_always_between_1_and_6():
    rng = random.Random(1)
    rolls = {roll(rng) for _ in range(500)}
    assert rolls == {1, 2, 3, 4, 5, 6}


def test_find_leaders_returns_one_or_more_players():
    assert find_leaders({"A": 3, "B": 5, "C": 2}) == ["B"]
    assert find_leaders({"A": 6, "B": 6, "C": 2}) == ["A", "B"]


def test_duel_without_tie_has_one_round():
    winner, rounds = duel(["A", "B", "C"], FakeRng([2, 5, 1]))
    assert winner == "B"
    assert rounds == [{"A": 2, "B": 5, "C": 1}]


def test_duel_only_tied_players_roll_again():
    # Round 1: A and C tie with 6. Round 2: only A and C roll; C wins.
    winner, rounds = duel(["A", "B", "C"], FakeRng([6, 3, 6, 2, 4]))
    assert winner == "C"
    assert rounds == [{"A": 6, "B": 3, "C": 6}, {"A": 2, "C": 4}]


def test_duel_is_repeatable_with_same_seed():
    players = ["A", "B", "C", "D"]
    assert duel(players, random.Random(42)) == duel(players, random.Random(42))


def test_play_asks_again_after_invalid_input():
    answers = iter(["Solo", "A, B"])
    output = []
    winner = play(
        input_fn=lambda prompt: next(answers),
        print_fn=output.append,
        rng=FakeRng([1, 4]),
    )
    assert "Please enter at least 2 players." in output
    assert winner == "B"
    assert output[-1] == "Winner: B"


def test_play_shows_tie_message():
    answers = iter(["A, B"])
    output = []
    play(input_fn=lambda prompt: next(answers), print_fn=output.append, rng=FakeRng([5, 5, 2, 3]))
    assert "Tie! A, B roll again." in output
    assert output[-1] == "Winner: B"


def test_duel_lowest_sum_picks_lowest_total():
    rng = FakeRng([1, 2, 6, 5, 3, 4])
    loser, rounds = duel_lowest_sum(["A", "B", "C"], rng)
    assert loser == "A"
    assert rounds == [{"A": (1, 2), "B": (6, 5), "C": (3, 4)}]


def test_duel_lowest_sum_only_tied_lowest_roll_again():
    # Round 1: A=3, B=10, C=3 tie for lowest. Round 2: A=2, C=6, so A is picked.
    rng = FakeRng([1, 2, 5, 5, 2, 1, 1, 1, 3, 3])
    loser, rounds = duel_lowest_sum(["A", "B", "C"], rng)
    assert loser == "A"
    assert list(rounds[1]) == ["A", "C"]
