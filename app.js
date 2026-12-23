// Reads the saved answer from assets/demo.json and draws it.
// src/charts.py writes that file, so the page is only as fresh as its last run.

// Pen strokes for the hand-drawn words. Each letter is 200 tall and starts at x = 0.
const LETTERS = {
  A: { width: 128, strokes: ["M2 202Q34 110 62 0", "M60 -4Q90 96 126 200", "M22 134L106 129"] },
  F: { width: 96, strokes: ["M8 -6Q3 100 9 204", "M-8 4L98 -2", "M8 96L80 92"] },
  I: { width: 26, strokes: ["M14 4Q9 100 15 198"], orange: true },
  L: { width: 92, strokes: ["M8 -4Q12 100 7 200", "M-6 197L92 192"] },
  P: { width: 104, strokes: ["M8 -4Q3 100 9 206", "M-8 4C132 -14 138 112 8 108"] },
  T: { width: 126, strokes: ["M0 4L128 -2", "M64 2Q69 100 62 204"] },
  U: { width: 112, strokes: ["M6 -4C2 120 0 200 58 198C116 196 112 120 108 -2"] },
  W: { width: 170, strokes: ["M0 -2Q16 100 42 200", "M42 198Q68 120 84 40", "M84 42Q104 120 128 200", "M128 198Q152 100 168 -4"] },
};

function letter(words) {
  let x = 0;
  let n = 0;
  let paths = "";
  for (const char of words.toUpperCase()) {
    if (char === " ") {
      x += 40;
      continue;
    }
    const { width, strokes, orange } = LETTERS[char];
    for (const d of strokes) {
      paths += `<path class="pen" style="--n:${n++}" transform="translate(${x})" d="${d}" pathLength="1"
        stroke="${orange ? "#FF7A3C" : "#FFFFFF"}" stroke-width="${orange ? 36 : 28}"/>`;
    }
    x += width + 44;
  }
  // The filter roughens the edges a little, like marker on paper.
  return `<svg viewBox="-24 -24 ${x - 44 + 48} 250" preserveAspectRatio="xMinYMid meet" role="img" aria-label="${words}">
    <filter id="rough" x="-5%" y="-10%" width="110%" height="120%">
      <feTurbulence baseFrequency=".03" numOctaves="1" seed="4"/>
      <feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <g filter="url(#rough)" fill="none" stroke-linecap="round" stroke-linejoin="round">${paths}</g>
  </svg>`;
}

// Fifty strokes stand for 0 to 100 percent. Orange ones are the chance of a jump.
function strokeScale(chance, cutoff) {
  let marks = "";
  for (let i = 0; i < 50; i++) {
    const lean = [1, -1, 0, 1.5, -0.5][i % 5];
    const top = 6 + [0, 3, 1, 4, 2][(i * 3) % 5];
    const on = i < Math.round(chance * 50);
    marks += `<path d="M${i * 8 + 4 + lean} ${top}L${i * 8 + 4 - lean} 40" stroke="${on ? "#FF7A3C" : "#4A5F92"}" stroke-width="${on ? 4.5 : 3}"/>`;
  }
  const x = cutoff * 400;
  const side = cutoff > 0.6 ? 'text-anchor="end"' : "";
  return `<svg class="strokes" viewBox="0 0 400 66" role="img" aria-label="Chance ${percent(chance)}, cutoff ${percent(cutoff)}">
    <g stroke-linecap="round">${marks}<path d="M${x} 0V60" stroke="#FFFFFF" stroke-width="2.5"/></g>
    <text x="${x + (side ? -8 : 8)}" y="61" ${side} fill="#FFFFFF" font-size="15">${percent(cutoff)} cutoff</text>
  </svg>`;
}

const percent = (p) => (p > 0 && p < 0.01 ? "under 1%" : `${Math.round(p * 100)}%`);

function showAnswer({ as_of, price, jump_probability, cutoff, advice }) {
  const date = new Date(`${as_of}T12:00:00`);
  const long = (d) => d.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
  const short = (d) => d.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" });
  const fill = /fill/i.test(advice);
  const $ = (id) => document.getElementById(id);

  $("lettering").innerHTML = letter(fill ? "Fill up" : "Wait");
  $("asof").innerHTML = `Forecast from prices up to <strong>${long(date)}</strong>.`;
  $("chance").textContent = percent(jump_probability);
  const next = new Date(date);
  next.setDate(next.getDate() + 1);
  $("next").textContent = short(next);
  $("strokes").innerHTML = strokeScale(jump_probability, cutoff);
  $("why").textContent = fill
    ? `That's at or above the ${percent(cutoff)} cutoff, so the advice was to fill up.`
    : `That's below the ${percent(cutoff)} cutoff, so the advice was to wait.`;
  $("price").innerHTML = `The average was <strong>$${price.toFixed(2)}</strong> a gallon on ${short(date)}.`;
  $("reason").hidden = false;
}

async function load(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url}: ${response.status}`);
  return response;
}

async function showHistory() {
  const small = matchMedia("(max-width: 760px)");
  const draw = async () => {
    const file = small.matches ? "assets/history-small.svg" : "assets/history.svg";
    const box = document.getElementById("history");
    box.innerHTML = await (await load(file)).text();
    const svg = box.querySelector("svg");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Line drawing of the Columbus average: short, sharp jumps in orange, each followed by a slow decline.");
  };
  small.addEventListener("change", draw);
  await draw();
}

const failed = (error) => {
  console.error(error);
  document.getElementById("asof").textContent =
    "The saved answer didn't load. Run \"python -m http.server\" in the project folder and open http://localhost:8000.";
};
load("assets/demo.json").then((r) => r.json()).then(showAnswer).catch(failed);
showHistory().catch(failed);
