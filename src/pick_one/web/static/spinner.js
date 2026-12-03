// Draws the spinner wheel and spins it so the pointer stops on the item
// the server already picked. The result is decided in Python, not here.
(function () {
  const canvas = document.getElementById("wheel");
  if (!canvas) {
    return;
  }

  const items = JSON.parse(canvas.dataset.items);
  const resultIndex = Number(canvas.dataset.resultIndex);
  const resultBox = document.getElementById("spinner-result");
  const ctx = canvas.getContext("2d");
  const size = canvas.width;
  const center = size / 2;
  const slice = (2 * Math.PI) / items.length;
  const colors = [
    "#ffd6a5", "#caffbf", "#9bf6ff", "#bdb2ff", "#ffc6ff", "#fdffb6",
    "#ffadad", "#a0c4ff", "#d0f4de", "#fcf6bd", "#e4c1f9", "#a9def9",
  ];

  function label(text) {
    return text.length > 14 ? text.slice(0, 13) + "…" : text;
  }

  function draw(rotation) {
    ctx.clearRect(0, 0, size, size);
    items.forEach(function (item, i) {
      const start = rotation + i * slice;
      ctx.beginPath();
      ctx.moveTo(center, center);
      ctx.arc(center, center, center - 4, start, start + slice);
      ctx.closePath();
      ctx.fillStyle = colors[i % colors.length];
      ctx.fill();
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 2;
      ctx.stroke();

      // Keep the names readable: flip the text on the left half of the wheel.
      const middle = start + slice / 2;
      const onLeft = Math.cos(middle) < 0;
      ctx.save();
      ctx.translate(center, center);
      ctx.rotate(onLeft ? middle + Math.PI : middle);
      ctx.textAlign = onLeft ? "left" : "right";
      ctx.fillStyle = "#1d2b53";
      ctx.font = "bold 16px system-ui, sans-serif";
      ctx.fillText(label(item), onLeft ? -(center - 16) : center - 16, 6);
      ctx.restore();
    });
  }

  // The pointer is at the top (-90 degrees). Rotate so the middle of the
  // picked slice ends there, after five full turns.
  const target = 5 * 2 * Math.PI - Math.PI / 2 - (resultIndex + 0.5) * slice;
  const duration = 3500;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (reduceMotion) {
    draw(target);
    return;
  }

  resultBox.hidden = true;
  const startTime = performance.now();

  function frame(now) {
    const t = Math.min((now - startTime) / duration, 1);
    const eased = 1 - Math.pow(1 - t, 3);
    draw(target * eased);
    if (t < 1) {
      requestAnimationFrame(frame);
    } else {
      resultBox.hidden = false;
    }
  }

  requestAnimationFrame(frame);
})();
