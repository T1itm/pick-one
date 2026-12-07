# Pick-One

Pick-One is a small game app that helps friends fairly decide who pays, who goes first, or who takes the penalty.

## Intended users
Groups of friends or classmates who want a fun, fair way to decide something by chance.

## Features
- Main menu to choose a game
- Ladder game
- Spinner
- Dice duel

## Setup and run
Requirements: Python 3.11 or later.

    git clone https://github.com/T1itm/pick-one.git
    cd pick-one
    python3 -m venv .venv
    source .venv/bin/activate    # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    pip install -e .
    python -m pick_one    # terminal version
    python -m pick_one.web    # web version, then open http://127.0.0.1:5000

## Example usage
Terminal version (ladder game):

```text
$ python -m pick_one
Choose a game: 1
Enter 2-10 names separated by commas: Ann, Ben
Enter 2 results separated by commas: x, y
(the ladder is drawn here)
Ann -> y
Ben -> x
```

Web version: run `python -m pick_one.web`, open http://127.0.0.1:5000, choose Ladder, and enter the names `Ann, Ben` and the results `x, y`.

## Team
- seunghochoii
- sdjun25
- godyanya5252

## License
This project is released under the MIT License. We chose MIT because it is simple, permissive, and well suited to a small course project that others may reuse. See [LICENSE](LICENSE).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Current limitations
- Ladder, spinner, and dice duel all work in both the terminal and the web version.
- All three web pages have animations: the spinner wheel turns, each player's two dice roll, and the ladder draws each player's path.
- The dice duel rules differ between versions: in the terminal each player rolls one die and the highest roll wins; on the web page each player rolls two dice and the lowest total is picked.
- Local use only: there is no hosted version, so run it on your own computer.
- On macOS, port 5000 may clash with AirPlay Receiver and return 403: turn off AirPlay Receiver or run on another port, e.g. `flask --app pick_one.web.app:create_app run --port 5001`.
