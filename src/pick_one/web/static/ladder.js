// Animates the ladder paths the server already worked out.
// Who ends up where is decided in Python (trace in pick_one.ladder), not here.
// This script only draws the walk, so the rules stay in one place.
(function () {
  const svg = document.querySelector("svg.ladder");
  if (!svg) {
    return;
  }

  const SVG_NS = "http://www.w3.org/2000/svg";
  const left = Number(svg.dataset.left);
  const gap = Number(svg.dataset.gap);
  const rowGap = Number(svg.dataset.rowGap);
  const railTop = Number(svg.dataset.railTop);
  const railBottom = Number(svg.dataset.railBottom);
  // paths[i][k] = the line player i is on after the first k rows (k = 0 .. rows)
  const paths = JSON.parse(svg.dataset.paths);

  const layer = svg.querySelector(".paths");
  const players = svg.querySelectorAll(".player");
  const resultLabels = svg.querySelectorAll(".result");
  const items = document.querySelectorAll("#matches li");
  const hint = document.querySelector(".ladder-hint");
  const controls = document.querySelector(".ladder-controls");
  const colors = [
    "#e63946", "#1982c4", "#2a9d8f", "#f4a261", "#6a4c93",
    "#8ac926", "#ff595e", "#264653", "#bc4749", "#7b2cbf",
  ];
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const SPEED = 0.35; // pixels per millisecond for one name
  const FAST = 0.8; // pixels per millisecond for "Show all results"
  const running = new Map(); // player index -> { path, dot, frame }

  function x(line) {
    return left + line * gap;
  }

  function y(row) {
    // Row r (1-based) is drawn at the same height as its rungs in the template.
    return railTop + row * rowGap;
  }

  function pathData(index) {
    const steps = paths[index];
    let d = "M " + x(steps[0]) + " " + railTop;
    for (let row = 1; row < steps.length; row++) {
      d += " L " + x(steps[row - 1]) + " " + y(row); // walk down to this row
      if (steps[row] !== steps[row - 1]) {
        d += " L " + x(steps[row]) + " " + y(row); // cross the rung
      }
    }
    return d + " L " + x(steps[steps.length - 1]) + " " + railBottom;
  }

  function endLine(index) {
    const steps = paths[index];
    return steps[steps.length - 1];
  }

  function reveal(index) {
    const color = colors[index % colors.length];
    resultLabels[endLine(index)].classList.add("hit");
    resultLabels[endLine(index)].style.fill = color;
    items[index].hidden = false;
    items[index].style.borderLeftColor = color;
  }

  function clear(index) {
    const state = running.get(index);
    if (state) {
      cancelAnimationFrame(state.frame);
      state.path.remove();
      state.dot.remove();
      running.delete(index);
    }
    const label = resultLabels[endLine(index)];
    label.classList.remove("hit");
    label.style.fill = "";
    items[index].hidden = true;
  }

  function clearAll() {
    players.forEach(function (_, index) {
      clear(index);
    });
  }

  function walk(index, speed) {
    clear(index);
    const color = colors[index % colors.length];

    const path = document.createElementNS(SVG_NS, "path");
    path.setAttribute("d", pathData(index));
    path.setAttribute("class", "trace");
    path.setAttribute("stroke", color);
    layer.appendChild(path);

    const dot = document.createElementNS(SVG_NS, "circle");
    dot.setAttribute("class", "dot");
    dot.setAttribute("r", "7");
    dot.setAttribute("fill", color);
    dot.setAttribute("cx", x(paths[index][0]));
    dot.setAttribute("cy", railTop);
    layer.appendChild(dot);

    const state = { path: path, dot: dot, frame: 0 };
    running.set(index, state);

    if (reduceMotion) {
      dot.remove();
      reveal(index);
      return;
    }

    const length = path.getTotalLength();
    const duration = length / speed;
    const startTime = performance.now();
    path.style.strokeDasharray = String(length);
    path.style.strokeDashoffset = String(length);

    function tick(now) {
      const t = Math.min((now - startTime) / duration, 1);
      path.style.strokeDashoffset = String(length * (1 - t));
      const point = path.getPointAtLength(length * t);
      dot.setAttribute("cx", point.x);
      dot.setAttribute("cy", point.y);
      if (t < 1) {
        state.frame = requestAnimationFrame(tick);
      } else {
        dot.remove();
        path.style.strokeDasharray = "none";
        reveal(index);
      }
    }
    state.frame = requestAnimationFrame(tick);
  }

  // With scripts on, results start hidden so the walk is not spoiled.
  // Without scripts the server-rendered list stays visible.
  items.forEach(function (item) {
    item.hidden = true;
  });
  hint.hidden = false;
  controls.hidden = false;

  players.forEach(function (player, index) {
    player.addEventListener("click", function () {
      walk(index, SPEED);
    });
    player.addEventListener("keydown", function (event) {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        walk(index, SPEED);
      }
    });
  });

  document.getElementById("show-all").addEventListener("click", function () {
    players.forEach(function (_, index) {
      walk(index, FAST);
    });
  });

  document.getElementById("reset-paths").addEventListener("click", clearAll);
})();
