// Draws the app from assets/app.json, which `python -m src.predict` writes.
// The page is only as fresh as that file.

const $ = (id) => document.getElementById(id);
const calmMotion = matchMedia("(prefers-reduced-motion: reduce)");

// --- Dates are "2026-12-23" strings; noon avoids time zone surprises ---
const toDate = (day) => new Date(`${day}T12:00:00`);
const toDay = (date) => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
const addDays = (day, n) => { const d = toDate(day); d.setDate(d.getDate() + n); return toDay(d); };
const format = (day, options) => toDate(day).toLocaleDateString("en-US", options);
const shortDate = (day) => format(day, { month: "short", day: "numeric" });
const weekday = (day) => format(day, { weekday: "long" });

const NOW = toDay(new Date());
const near = { [addDays(NOW, -1)]: "yesterday", [NOW]: "today", [addDays(NOW, 1)]: "tomorrow" };
const spoken = (day) => near[day] ?? `on ${shortDate(day)}`;

const percent = (p) => (p > 0 && p < 0.01 ? "<1%" : `${Math.round(p * 100)}%`);
const dollars = (p) => `$${p.toFixed(2)}`;

let data;           // the file's contents
let week;           // forecast days by date
let selected;       // the day picked on the Calendar tab
let month;          // the month shown, as "2026-12"

const risky = (chance) => chance >= data.cutoff;

// True or false once both days have a price, otherwise null.
function jumped(day) {
  const price = data.prices[day], before = data.prices[addDays(day, -1)];
  return price && before ? Math.round((price - before) * 1000) >= 50 : null;
}

// --- Today ---
// The dial is ten straight sides, so it looks angular instead of round.
function drawDial(chance, tone) {
  const at = (share, r) => {
    const angle = Math.PI * (1 - share);
    return `${(177 + r * Math.cos(angle)).toFixed(1)} ${(164 - r * Math.sin(angle)).toFixed(1)}`;
  };
  const sides = Array.from({ length: 11 }, (_, i) => at(i / 10, 146)).join("L");
  $("dial-picture").innerHTML = `
    <g fill="none" stroke-width="20"><path d="M${sides}" stroke="#232932"/>
    <path class="${tone}" d="M${sides}" stroke="currentColor" pathLength="100" stroke-dasharray="${chance * 100} 200"/></g>
    <path d="M${at(chance, 128)}L${at(chance, 162)}" stroke="#F2F4F7" stroke-width="4"/>`;
  $("chance").textContent = percent(chance);
}

let frame;
function sweepDial() {
  const { chance } = data.week[0], tone = risky(chance) ? "risk" : "calm";
  cancelAnimationFrame(frame);
  if (calmMotion.matches) return drawDial(chance, tone);
  const start = performance.now();
  const step = (now) => {
    const t = Math.min(1, Math.max(0, now - start) / 900);
    drawDial(chance * (1 - (1 - t) ** 3), tone);
    if (t < 1) frame = requestAnimationFrame(step);
  };
  step(start);
}

function showToday() {
  const next = data.week[0], fill = risky(next.chance), when = spoken(next.date);
  const price = data.prices[data.as_of], before = data.prices[addDays(data.as_of, -1)];
  $("latest").textContent = `Regular gas · latest, ${shortDate(data.as_of)}`;
  $("price").textContent = dollars(price);
  if (before) {
    const cents = (price - before) * 100;
    $("change").textContent = `${cents > 0 ? "▲" : "▼"} ${Math.abs(cents).toFixed(1)}¢ ${spoken(data.as_of)}`;
    $("change").className = cents > 0 ? "risk" : "calm";
  }
  $("dial-picture").setAttribute("aria-label", `${percent(next.chance)} chance prices jump ${when}`);
  $("when").textContent = `chance prices jump ${when}`;
  $("call").textContent = fill ? "FILL UP" : "WAIT";
  $("call").className = `call ${fill ? "go" : "calm"}`;
  $("why").textContent = next.date < NOW
    ? "This forecast is out of date. Update the prices for a fresh one."
    : next.chance >= 0.5 ? `Prices will probably jump ${when}, so filling up now is the safer bet.`
    : fill ? "A jump is likely enough that filling up now is the safer bet."
    : "Prices should keep slipping, so waiting a day is the safer bet.";
  $("cutoff").textContent = percent(data.cutoff);
  showCard($("today-card"), next.date);
  sweepDial();
}

// --- Calendar ---
function showCard(card, day) {
  const f = week[day], price = data.prices[day];
  let label = format(day, { month: "long", day: "numeric", year: "numeric" });
  let head = "No data", body = "AAA has no figure for this day.", tone = "plain";
  if (f) {
    tone = risky(f.chance) ? "go" : "calm";
    label = `${weekday(day)}, ${shortDate(day)} · forecast`;
    head = `${risky(f.chance) ? "Fill up before" : "Calm day"} · ${percent(f.chance)}`;
    body = `Chance of a 5¢+ jump. Likely ${dollars(f.low)} to ${dollars(f.high)}.`;
  } else if (price) {
    head = dollars(price);
    const cents = (price - data.prices[addDays(day, -1)]) * 100;
    body = jumped(day) ? `A jump: up ${cents.toFixed(1)}¢ in one day.` : "City average for regular gas.";
  } else if (day > data.as_of) {
    head = "Too far out";
    body = "The forecast covers the next 7 days.";
  }
  card.className = `card ${tone}`;
  card.innerHTML = `<p class="label">${label}</p><p class="head">${head}</p><p class="body">${body}</p>`;
}

function showWeek() {
  $("week").innerHTML = data.week.map(({ date, chance }) => `
    <button data-day="${date}" class="${risky(chance) ? "risk" : "calm"}" aria-pressed="${date === selected}"
      aria-label="${weekday(date)}, ${percent(chance)} chance of a jump">
      <span class="name">${date === NOW ? "Today" : format(date, { weekday: "short" })}</span>
      <span class="odds">${percent(chance)}</span></button>`).join("");
}

function showMonth() {
  const first = `${month}-01`;
  const length = new Date(+month.slice(0, 4), +month.slice(5), 0).getDate();
  const days = Array.from({ length }, (_, i) => addDays(first, i));
  const known = days.map((day) => data.prices[day]).filter(Boolean);
  const low = Math.min(...known), spread = Math.max(...known) - low || 1;
  $("month").textContent = format(first, { month: "long", year: "numeric" });
  $("cells").innerHTML = days.map((day, i) => {
    const price = data.prices[day], f = week[day];
    const heat = price ? (price - low) / spread : 0;
    const look = price ? `background:color-mix(in srgb, var(--heat) ${Math.round(heat * 100)}%, #28303C);` : "";
    const start = i ? "" : `grid-column:${toDate(first).getDay() + 1};`;
    const kind = price ? "past" : f ? `forecast ${risky(f.chance) ? "risk" : "calm"}` : "";
    const small = price ? price.toFixed(2) : f ? percent(f.chance) : "";
    return `<button data-day="${day}" class="${kind}" style="${start}${look}" aria-pressed="${day === selected}"
      aria-label="${shortDate(day)}, ${small || "no figure"}"><b>${i + 1}</b>${small && `<small>${small}</small>`}</button>`;
  }).join("");
  $("earlier").disabled = month <= Object.keys(data.prices)[0].slice(0, 7);
  $("later").disabled = month >= data.week.at(-1).date.slice(0, 7);
}

function showCalendar() {
  showWeek();
  showMonth();
  showCard($("day-card"), selected);
}

function pickDay(event) {
  const day = event.target.closest("[data-day]")?.dataset.day;
  if (!day) return;
  const box = event.currentTarget;
  selected = day;
  month = day.slice(0, 7);
  showCalendar();
  box.querySelector(`[data-day="${day}"]`)?.focus({ preventScroll: true });
}

function moveMonth(step) {
  const d = toDate(`${month}-01`);
  d.setMonth(d.getMonth() + step);
  month = toDay(d).slice(0, 7);
  showMonth();
}

// --- Guesses and the color choice stay in this browser ---
const recall = (key, fallback) => { try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; } };
const remember = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* private mode */ } };

function setTheme(name) {
  document.documentElement.dataset.theme = name;
  for (const button of $("colors").querySelectorAll("button")) button.setAttribute("aria-pressed", button.dataset.theme === name);
}

// --- Beat the model ---
let guesses = recall("guesses", {});

function showGame() {
  const { date, chance } = data.week[0], when = spoken(date), mine = guesses[date];
  const done = Object.keys(guesses).sort().filter((day) => jumped(day) !== null);
  const score = (who) => done.filter((day) => guesses[day][who] === jumped(day)).length;
  const last = done.at(-1);
  const right = (who) => guesses[last][who] === jumped(last);
  const lastLine = last ? `${shortDate(last)}: ${jumped(last) ? "prices jumped" : "no jump"}. ${
    right("you") ? (right("model") ? "You both got it." : "You beat the model!") : right("model") ? "The model got this one." : "You both missed."}` : "";
  const word = (yes) => (yes ? "Yes" : "No");
  $("game").innerHTML = `
    <div class="top"><h2>Beat the model</h2><span class="score">You ${score("you")} · Model ${score("model")}</span></div>
    ${last ? `<p class="result">${lastLine}</p>` : ""}
    <p>${mine ? `You said ${word(mine.you)}, the model says ${word(mine.model)}. Come back when the next price is in.`
      : date < NOW ? "Update the prices to play the next round." : `Will gas jump 5¢ or more ${when}?`}</p>
    ${date < NOW && !mine ? "" : `<div class="answers">${[true, false].map((yes) =>
      `<button data-guess="${yes}" aria-pressed="${mine?.you === yes}">${word(yes)}</button>`).join("")}</div>`}`;
}

function guess(event) {
  const answer = event.target.closest("[data-guess]")?.dataset.guess;
  const { date, chance } = data.week[0];
  if (!answer || date < NOW) return;
  guesses = { ...guesses, [date]: { you: answer === "true", model: chance >= 0.5 } };
  remember("guesses", guesses);
  showGame();
  $("game").querySelector(`[data-guess="${answer}"]`).focus({ preventScroll: true });
}

// --- Tabs: tap a line, swipe, or use the arrow keys ---
const tabs = [...$("tabs").children];
const screens = [...$("track").children];
let tab = 0;

function openTab(next) {
  next = Math.max(0, Math.min(2, next));
  if (next === tab) return;
  tab = next;
  tabs.forEach((button, i) => { button.setAttribute("aria-selected", i === tab); button.tabIndex = i === tab ? 0 : -1; });
  screens.forEach((screen, i) => { screen.inert = i !== tab; });
  $("track").style.transform = `translateX(${-tab * 100 / 3}%)`;
  if (tab === 0 && data) sweepDial();
}

tabs.forEach((button, i) => button.addEventListener("click", () => openTab(i)));
$("tabs").addEventListener("keydown", (event) => {
  const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
  if (step) { openTab(tab + step); tabs[tab].focus(); }
});
let from = null;
$("screens").addEventListener("pointerdown", (event) => { from = [event.clientX, event.clientY]; });
addEventListener("pointercancel", () => { from = null; });
addEventListener("pointerup", (event) => {
  if (!from) return;
  const across = event.clientX - from[0], down = event.clientY - from[1];
  from = null;
  if (Math.abs(across) > 50 && Math.abs(across) > 2 * Math.abs(down)) openTab(tab + (across < 0 ? 1 : -1));
});

$("week").addEventListener("click", pickDay);
$("cells").addEventListener("click", pickDay);
$("earlier").addEventListener("click", () => moveMonth(-1));
$("later").addEventListener("click", () => moveMonth(1));
$("game").addEventListener("click", guess);
$("colors").addEventListener("click", (event) => {
  const { theme } = event.target.dataset;
  if (theme) { setTheme(theme); remember("theme", theme); }
});
setTheme(recall("theme", "orange"));

async function start() {
  const response = await fetch("assets/app.json", { cache: "no-store" });
  if (!response.ok) throw new Error(`assets/app.json: ${response.status}`);
  data = await response.json();
  week = Object.fromEntries(data.week.map((day) => [day.date, day]));
  selected = data.week[0].date;
  month = selected.slice(0, 7);
  showToday();
  showCalendar();
  showGame();
}
start().catch((error) => {
  console.error(error);
  $("latest").textContent = "The forecast didn't load. Open the app with run_demo.bat.";
});
