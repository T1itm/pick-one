# Pick-One: Final Submission

> Draft. Items marked TBD will be filled in after the remaining pull requests are merged.

## Links
- Repository: https://github.com/T1itm/pick-one
- Project board: https://github.com/orgs/T1itm/projects/1
- Release tag: TBD
- Assessed commit: TBD

## How to run
Requirements: Python 3.11 or later.

```bash
git clone https://github.com/T1itm/pick-one.git
cd pick-one
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
python -m pick_one        # terminal version
python -m pick_one.web    # web version, then open http://127.0.0.1:5000
pytest                    # run the tests
```

Sample input: enter names separated by commas, for example `Dongjun, Seungho, Jiho`.

## Contribution summary

### seunghochoii
- Repository setup: README, MIT LICENSE, CODE_OF_CONDUCT ([#1](https://github.com/T1itm/pick-one/issues/1), [PR #2](https://github.com/T1itm/pick-one/pull/2))
- Ladder game ([#7](https://github.com/T1itm/pick-one/issues/7)): TBD
- Reviews: [PR #4](https://github.com/T1itm/pick-one/pull/4), [PR #11](https://github.com/T1itm/pick-one/pull/11), [PR #16](https://github.com/T1itm/pick-one/pull/16)

### sdjun25
- Project structure and CI ([PR #4](https://github.com/T1itm/pick-one/pull/4))
- Terminal main menu ([#6](https://github.com/T1itm/pick-one/issues/6), [PR #10](https://github.com/T1itm/pick-one/pull/10))
- Spinner game logic and tests ([#8](https://github.com/T1itm/pick-one/issues/8), [PR #11](https://github.com/T1itm/pick-one/pull/11))
- Connected spinner and dice duel to the menu ([#12](https://github.com/T1itm/pick-one/issues/12), [PR #14](https://github.com/T1itm/pick-one/pull/14))
- Flask web app skeleton and package settings ([#15](https://github.com/T1itm/pick-one/issues/15), [PR #16](https://github.com/T1itm/pick-one/pull/16))
- Base layout blocks follow-up ([#18](https://github.com/T1itm/pick-one/issues/18), [PR #20](https://github.com/T1itm/pick-one/pull/20))
- Spinner web page ([#21](https://github.com/T1itm/pick-one/issues/21), [PR #22](https://github.com/T1itm/pick-one/pull/22))
- CI maintenance: GitHub Actions update ([#25](https://github.com/T1itm/pick-one/issues/25), [PR #26](https://github.com/T1itm/pick-one/pull/26))
- Reviews: [PR #5](https://github.com/T1itm/pick-one/pull/5), [PR #13](https://github.com/T1itm/pick-one/pull/13), [PR #19](https://github.com/T1itm/pick-one/pull/19)

### godyanya5252
- CONTRIBUTING guide and PR template ([#3](https://github.com/T1itm/pick-one/issues/3), [PR #5](https://github.com/T1itm/pick-one/pull/5))
- Dice duel game logic and tests ([#9](https://github.com/T1itm/pick-one/issues/9), [PR #13](https://github.com/T1itm/pick-one/pull/13))
- README setup instructions and contributing link ([#17](https://github.com/T1itm/pick-one/issues/17), [PR #19](https://github.com/T1itm/pick-one/pull/19))
- Dice duel web page: TBD
- Reviews: [PR #2](https://github.com/T1itm/pick-one/pull/2), [PR #10](https://github.com/T1itm/pick-one/pull/10), [PR #14](https://github.com/T1itm/pick-one/pull/14), [PR #16](https://github.com/T1itm/pick-one/pull/16)

## Development examples

### 1. A failing CI run caught a broken test file (PR #4)
- **What happened:** The first CI run on [PR #4](https://github.com/T1itm/pick-one/pull/4) failed with `IndentationError` in `tests/test_smoke.py`. Line 5 was not indented inside the test function.
- **How we found it:** We opened the failed GitHub Actions log and read the pytest error, which pointed to the exact file and line.
- **What changed:** Fixed the indentation in a new commit on the same branch. CI passed, and a teammate approved the PR before merging.
- **Why it matters:** CI caught the problem before it reached `main`, and the PR history shows the failure, the fix, and the passing run.
- **AI involvement:** The setup files were drafted with Claude. The error came from extra and missing spaces when the code was pasted into GitHub's web editor. A team member found it in the CI log and fixed it by hand.

### 2. A review changed a name and recorded a scope change (PR #14)
- **What happened:** [Issue #12](https://github.com/T1itm/pick-one/issues/12) planned to connect only the spinner to the menu. While it was open, the dice duel ([PR #13](https://github.com/T1itm/pick-one/pull/13)) was merged, so [PR #14](https://github.com/T1itm/pick-one/pull/14) connected both games.
- **Review:** The reviewer suggested (1) recording in #12 that the dice duel was included, and (2) renaming `PLAYERS` to `GAME_RUNNERS`, because "players" also means the people in the dice duel.
- **What changed:** The scope change was added to the issue's comments and acceptance criteria, and the table was renamed to `GAME_RUNNERS` in a new commit before merging.
- **Why it matters:** The name now says what the table holds (a function that runs each game), and the issue matches what was actually built.
- **AI involvement:** Claude drafted the menu change and tests. The rename came from a human reviewer, and the author applied it after agreeing with the reason.

## Known limitations
- Runs only on a local machine. There are no accounts, online play, or saved history.
- Ladder: TBD
- Web pages: TBD (spinner page in PR #22; ladder and dice duel pages TBD)
- No animation or JavaScript yet.
- Tested by CI on Ubuntu with Python 3.12.

## Changes after the assessed version
TBD
