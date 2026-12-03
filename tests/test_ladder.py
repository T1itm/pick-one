import random

import pytest

from pick_one.ladder import (
    CELL,
    build_ladder,
    compute_outcomes,
    display_width,
    pad,
    parse_items,
    play,
    render,
    trace,
    validate_names,
    validate_results,
)


def test_parse_items_splits_and_trims_but_keeps_empty_items():
    assert parse_items(" A, B ,C") == ["A", "B", "C"]
    assert parse_items("A,,B") == ["A", "", "B"]


def test_display_width_counts_korean_as_two_columns():
    assert display_width("abc") == 3
    assert display_width("철수") == 4
    assert pad("철수") == "철수" + " " * (CELL - 4)


def test_validate_names_accepts_valid_names():
    assert validate_names(["A", "B"]) == ["A", "B"]


@pytest.mark.parametrize(
    "names",
    [["A"], [str(n) for n in range(11)], ["A", ""], ["A", "A"], ["A", "abcdefgh"], ["A", "철수영희"]],
)
def test_validate_names_rejects_invalid_names(names):
    with pytest.raises(ValueError):
        validate_names(names)


def test_validate_results_allows_duplicates_but_checks_count_and_empty():
    assert validate_results(["X", "O", "X"], 3) == ["X", "O", "X"]
    with pytest.raises(ValueError):
        validate_results(["X", "O"], 3)
    with pytest.raises(ValueError):
        validate_results(["X", ""], 2)
    with pytest.raises(ValueError):
        validate_results(["X", "abcdefgh"], 2)


def test_build_ladder_has_requested_shape():
    ladder = build_ladder(4, rows=5, rng=random.Random(1))
    assert len(ladder) == 5
    assert all(len(row) == 3 for row in ladder)


def test_build_ladder_never_places_rungs_side_by_side():
    for seed in range(200):
        for row in build_ladder(10, rng=random.Random(seed)):
            assert not any(row[i] and row[i + 1] for i in range(len(row) - 1))


def test_build_ladder_is_repeatable_with_same_seed():
    assert build_ladder(5, rng=random.Random(7)) == build_ladder(5, rng=random.Random(7))


def test_trace_with_no_rungs_stays_on_same_line():
    ladder = [[False, False], [False, False]]
    assert [trace(ladder, s) for s in range(3)] == [0, 1, 2]


def test_trace_single_rung_swaps_two_lines():
    assert compute_outcomes([[True]], 2) == [1, 0]


def test_trace_follows_rungs_across_rows():
    ladder = [[True, False], [False, True]]
    assert compute_outcomes(ladder, 3) == [2, 0, 1]


def test_every_player_gets_a_different_result():
    for seed in range(200):
        for count in range(2, 11):
            ladder = build_ladder(count, rng=random.Random(seed))
            assert sorted(compute_outcomes(ladder, count)) == list(range(count))


def test_render_aligns_korean_and_english_names():
    ladder = [[True, False]]
    text = render(ladder, ["철수", "영희", "Min"], ["꽝", "당첨", "꽝"])
    top, rung_line, bottom = text.splitlines()
    assert top == pad("철수") + pad("영희") + "Min"
    assert rung_line == "|" + "-" * (CELL - 1) + "|" + " " * (CELL - 1) + "|"
    assert bottom == pad("꽝") + pad("당첨") + "꽝"


def test_play_retries_invalid_input_and_matches_every_player():
    answers = iter(["A", "A,B,C", "X,Y", "X,Y,Z"])
    printed = []
    matched = play(lambda _: next(answers), printed.append, random.Random(3))

    assert set(matched) == {"A", "B", "C"}
    assert sorted(matched.values()) == ["X", "Y", "Z"]
    assert any("Invalid input" in line for line in printed)
    assert any(line.startswith("A -> ") for line in printed)
