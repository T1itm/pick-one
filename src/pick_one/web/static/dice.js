(function () {
  const form = document.getElementById("dice-form");
  if (!form) return;

  const stage = document.getElementById("dice-stage");
  const errorBox = document.getElementById("dice-error");
  const button = form.querySelector("button");

  // Pip positions on a 3x3 grid (0 1 2 / 3 4 5 / 6 7 8)
  const PIPS = {
    1: [4],
    2: [0, 8],
    3: [0, 4, 8],
    4: [0, 2, 6, 8],
    5: [0, 2, 4, 6, 8],
    6: [0, 2, 3, 5, 6, 8],
  };
  const ROLL_MS = 1200;
  const TICK_MS = 90;

  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  const randomFace = () => Math.floor(Math.random() * 6) + 1;

  function makeDie() {
    const die = document.createElement("span");
    die.className = "die3";
    setFace(die, randomFace());
    return die;
  }

  function setFace(die, value) {
    die.dataset.value = value;
    die.setAttribute("aria-label", "Die showing " + value);
    die.innerHTML = "";
    for (let i = 0; i < 9; i++) {
      const cell = document.createElement("span");
      cell.className = "pip-cell";
      if (PIPS[value].includes(i)) {
        const pip = document.createElement("span");
        pip.className = "pip";
        cell.appendChild(pip);
      }
      die.appendChild(cell);
    }
  }

  // Shake the die and flip random faces, then land on the final value.
  async function rollDie(die, finalValue) {
    die.classList.add("rolling");
    const end = Date.now() + ROLL_MS;
    while (Date.now() < end) {
      setFace(die, randomFace());
      await sleep(TICK_MS);
    }
    setFace(die, finalValue);
    die.classList.remove("rolling");
  }

  async function playRound(round, number, isTie) {
    const wrap = document.createElement("div");
    wrap.className = "dice-round";

    if (isTie) {
      const tie = document.createElement("p");
      tie.className = "dice-tie";
      tie.textContent = "Tie! " + round.map((r) => r.name).join(", ") + " roll again.";
      wrap.appendChild(tie);
    }

    const title = document.createElement("h2");
    title.textContent = "Round " + number;
    wrap.appendChild(title);

    const list = document.createElement("ul");
    list.className = "dice-rolls";
    const rows = round.map((entry) => {
      const li = document.createElement("li");
      const name = document.createElement("span");
      name.className = "dice-name";
      name.textContent = entry.name;
      const d1 = makeDie();
      const d2 = makeDie();
      const total = document.createElement("span");
      total.className = "dice-total";
      total.textContent = "= ?";
      li.append(name, d1, d2, total);
      list.appendChild(li);
      return { entry, li, d1, d2, total };
    });
    wrap.appendChild(list);
    stage.appendChild(wrap);

    // Every player's dice roll at the same time.
    const rolling = rows.flatMap((r) => [
      rollDie(r.d1, r.entry.dice[0]),
      rollDie(r.d2, r.entry.dice[1]),
    ]);
    await Promise.all(rolling);

    rows.forEach((r) => {
      r.total.textContent = "= " + r.entry.total;
    });

    const low = Math.min(...round.map((e) => e.total));
    rows.forEach((r) => {
      if (r.entry.total === low) r.li.classList.add("lowest");
    });
    await sleep(900);
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    errorBox.textContent = "";
    stage.innerHTML = "";
    button.disabled = true;

    try {
      const response = await fetch(form.dataset.rollUrl, {
        method: "POST",
        body: new FormData(form),
      });
      const data = await response.json();
      if (!response.ok) {
        errorBox.textContent = data.error || "Something went wrong.";
        return;
      }

      for (let i = 0; i < data.rounds.length; i++) {
        await playRound(data.rounds[i], i + 1, i > 0);
      }

      const result = document.createElement("p");
      result.className = "dice-winner";
      result.innerHTML = "Picked: <strong></strong>";
      result.querySelector("strong").textContent = data.loser;
      stage.appendChild(result);
    } catch (err) {
      errorBox.textContent = "Could not reach the server. Try again.";
    } finally {
      button.disabled = false;
    }
  });
})();
